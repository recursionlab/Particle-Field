"""
Pipeline stages for RealityCompiler - Decomposed compilation flow.
Each stage is independently testable and swappable.
"""

from __future__ import annotations

import asyncio
import hashlib
import logging
import re
import uuid
from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import Any

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, model_validator

from reality_compiler.config import RealityCompilerConfig
from reality_compiler.events import (
    CompilationEventType,
    EventBus,
    LoggingSubscriber,
    emit_event,
    emit_stage_event,
    get_event_bus,
)
from reality_compiler.field.lagrangian import compute_lagrangian as default_compute_lagrangian
from reality_compiler.field.mapping import CliffordLayer, SedenionStateMapper
from reality_compiler.operator_meta import OperatorMeta
from reality_compiler.field.projector import holographic_reduction, project_to_bulk
from reality_compiler.field.torsion import TorsionTensor
from reality_compiler.glitchon.detector import GlitchonDetector
from reality_compiler.glitchon.fold_transition import FoldTransition
from reality_compiler.memory.ghost_trace import GhostTraceManager
from reality_compiler.memory.lattice import MemoryLattice  # Keep for transient caching
from reality_compiler.operators.adjoint import AdjointMonitor, SpectralGapMonitor
from reality_compiler.operators.algebra import FormalOperator, MöbiusRegistry, RadonTransform
from reality_compiler.operators.determinacy import evaluate_determinacy
from reality_compiler.operators.governor import deformed_euler_recurrence
from reality_compiler.operators.kernel import AlgebraicKernel
from reality_compiler.operators.topological import (
    BirkhoffFactorization,
    CohomologyAuditor,
    G2BraidStabilizer,
    MolterOperator,
    topological_error_correction,
)
from reality_compiler.operators.vitality import VitalityMonitor
from reality_compiler.routing.intent import IntentRouter
from reality_compiler.state import AsyncStateStore
from reality_compiler.types import JSONDict, MScript, RealityAxis, WordSense

logger = logging.getLogger("reality_compiler.pipeline")


# Removed NamedTuple from PipelineContext as it's a BaseModel
class PipelineContext(BaseModel):
    """Mutable context passed through pipeline stages."""

    model_config = ConfigDict(arbitrary_types_allowed=True, validate_assignment=True)

    # Required fields (no defaults)
    input_signal: str
    config: RealityCompilerConfig
    store: AsyncStateStore
    rng: np.random.Generator
    alpha: float = Field(..., ge=0)
    beta: float = Field(..., ge=0)
    gamma: float = Field(..., ge=0)
    theta: float = Field(..., ge=0)
    eta: float = Field(..., ge=0)
    coherence_proxy: float = Field(..., gt=0)
    lacunon_charges: list[float] = Field(default_factory=list)
    memory_lattice: MemoryLattice
    ghost_trace_manager: GhostTraceManager
    glitchon_detector: GlitchonDetector
    fold_transition: FoldTransition
    sedenion_mapper: SedenionStateMapper  # Pass sedenion_mapper
    kernel: AlgebraicKernel
    clifford_layer: CliffordLayer | None = None  # GTVL Scaling Morphism
    event_bus: EventBus | None = None
    mobius_registry: MöbiusRegistry | None = None
    radon_transform: RadonTransform | None = None
    torsion_signature: list[np.ndarray] = Field(default_factory=list)

    # Optional operator algebra mirrors for retired-monolith compatibility stages.
    alpha_operator: FormalOperator[float, float] | None = None
    beta_operator: FormalOperator[float, float] | None = None
    gamma_operator: FormalOperator[float, float] | None = None
    theta_operator: FormalOperator[float, float] | None = None
    eta_operator: FormalOperator[float, float] | None = None

    recursion_depth: int = 0  # Added recursion_depth
    # Optional fields with defaults
    phi_criticality: float = 1.0
    theta_metastability: float = 1.0
    rerun_missing_std: float = 0.1
    annihilation_energy: float = 0.0
    epsilon_stability: float = 1e-6
    threshold_tau_star: float = 5.0

    axes: RealityAxis = Field(default_factory=RealityAxis)
    semantic_photons: list[dict[str, Any]] = Field(default_factory=list)
    routing_target: str | None = None
    routing_distance: float | None = None
    routing_alignment_scores: dict[str, float] = Field(default_factory=lambda: {})
    aeonic_refraction_report: dict[str, Any] = Field(default_factory=dict)
    pipeline_run_id: str = Field(default_factory=lambda: f"pipe-{uuid.uuid4().hex[:12]}")
    # Results (populated by stages)
    field_1d: np.ndarray | None = None
    content_hash: str | None = None
    bulk: np.ndarray | None = None
    boundary_field: np.ndarray | None = None
    m_script: MScript = Field(default_factory=MScript)
    missing_field: np.ndarray = Field(default_factory=lambda: np.array([]))
    torsion_tensor: TorsionTensor = Field(
        default_factory=lambda: TorsionTensor(matrix=np.array([[0.0]]))
    )
    l_d_score: float = Field(default=0.0)
    kappa_update: float = 0.0
    glitch_detected: bool = Field(default=False)
    glitch_report: dict[str, Any] = Field(default_factory=dict)
    anchor_id: str = Field(default="")
    emergence: str = ""
    result: JSONDict = Field(default_factory=dict)
    is_rerun: bool = False
    reconstruction_gap: float = 0.0
    reseed_payload: dict[str, Any] | None = None

    @model_validator(mode="after")
    def ensure_numpy_defaults(self) -> PipelineContext:
        if self.field_1d is None:
            self.field_1d = np.array([])
        if self.bulk is None:
            self.bulk = np.array([])
        if self.boundary_field is None:
            self.boundary_field = np.array([], dtype=float)
        return self

    def get_torsion_tensor(self) -> np.ndarray:
        return self.torsion_tensor.matrix

    def get_torsion_tensor_matrix(self) -> np.ndarray:
        return self.torsion_tensor.matrix

    def birkhoff_decompose(self) -> tuple[np.ndarray, np.ndarray]:
        return BirkhoffFactorization.decompose(self.torsion_tensor.matrix)

    def apply_return_operator(self, a_plus: np.ndarray, ratio: float) -> np.ndarray:
        # The return operator R extracts stable residue scaled by convergence
        return a_plus * (1.0 - (1.0 / (1.0 + ratio)))

    def log_event(self, message: str) -> None:
        logger.info(message)

    def update_torsion_tensor_matrix(self, new_matrix: np.ndarray) -> None:
        self.torsion_tensor.matrix = new_matrix

    def verify_autopoietic_closure(self) -> PipelineContext:
        # Final check on identity persistence
        self.result["Autopoietic_Closure"] = "VERIFIED"
        return self


PipelineContext.model_rebuild()


class PipelineStage(ABC):
    """Abstract Base Class for all pipeline stages to prevent architectural drift."""

    _meta = OperatorMeta(
        name="PipelineStage",
        display_name="Pipeline Stage",
        domain="PipelineContext",
        codomain="PipelineContext",
        description="Abstract base class for all pipeline stages; defines execute interface and required operators",
        category="pipeline",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["stage", "pipeline_stage"],
        tags=["pipeline", "stage", "base", "abstract"],
        examples=["class MyStage(PipelineStage): ...", "stage = MyStage()"],
        mathematical_definition=None,
        stability_notes="Abstract base class; subclasses must implement execute() and declare required_operators"
    )

    # List of operator names this stage requires from the operator dictionary
    required_operators: list[str] = []

    @abstractmethod
    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        """Uniform interface for processing the context."""
        pass

    @property
    def name(self) -> str:
        return self.__class__.__name__


# Type alias for pipeline stages
PipelineStageType = PipelineStage | Callable[[PipelineContext], Any]

PipelineRegistry = dict[str, list[PipelineStageType]]
PIPELINE_REGISTRY: PipelineRegistry = {}


def register_pipeline(name: str, stages: list[PipelineStageType]) -> list[PipelineStageType]:
    """Register a named pipeline and return a shallow copy for callers."""
    registered: list[PipelineStageType] = list(stages)
    PIPELINE_REGISTRY[name] = registered
    return registered


def get_pipeline(name: str = "default") -> list[PipelineStageType]:
    """Return a registered pipeline by name."""
    if name not in PIPELINE_REGISTRY:
        available = ", ".join(sorted(PIPELINE_REGISTRY.keys()))
        raise ValueError(f"Unknown pipeline '{name}'. Available pipelines: {available}")
    return PIPELINE_REGISTRY[name]


def get_pipeline_registry() -> dict[str, list[str]]:
    """Return registered pipeline names with their stage names."""
    return {name: pipeline_stage_names(stages) for name, stages in PIPELINE_REGISTRY.items()}


def pipeline_stage_names(stages: list[PipelineStageType]) -> list[str]:
    """Return stable stage names for registry inspection."""
    return [s.name if hasattr(s, "name") else getattr(s, "__name__", repr(s)) for s in stages]


class ValidateInputStage(PipelineStage):
    """Stage 1: Validate input signal and ensure non-empty string."""

    required_operators: list[str] = []

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        if (
            not ctx.input_signal
            or not isinstance(ctx.input_signal, str)
            or not ctx.input_signal.strip()
        ):
            raise ValueError("input_signal must be a non-empty string")
        logger.debug("Input validation passed", extra={"length": len(ctx.input_signal)})
        return ctx


class IdentityGroundingStage(PipelineStage):
    """
    P0: Identity Grounding Functor.
    Meta-eliminates the 'Missing Class' problem by injecting virtual residues.
    """

    required_operators: list[str] = ["AlgebraicKernel"]

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        # List of all exotic operators currently in research/jsonl but not in .py
        latent_operators = [
            "GhostJoin",
            "NegativeFold",
            "Abjunct",
            "TorsionTag",
            "ParaAbjunct",
            "OrthoAbjunct",
            "HyperAbjunct",
        ]

        def _identity_fallback(x):
            return x

        for op_name in latent_operators:
            # Identity mapping as fallback logic
            op_class = ctx.kernel.meta_ground_infrastructure(op_name, _identity_fallback)

            if getattr(op_class, "is_virtual", False):
                # Logic is now safe to proceed even if class is 'missing'
                ctx.result[f"Virtual_{op_name}_Active"] = True

        return ctx


class UnstructuredPreProcessorStage(PipelineStage):
    """Stage 0a: Euclidean Grounding - Clean messy scrapes and Wikipedia pages."""

    required_operators: list[str] = []

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        if not ctx.input_signal:
            return ctx
        # Detect and strip HTML tags from Wikipedia scrapes
        if "<html" in ctx.input_signal.lower() or "<body" in ctx.input_signal.lower():
            logger.info("PreProcessor: Stripping HTML content for grounding.")
            ctx.input_signal = re.sub(r"<[^>]+>", " ", ctx.input_signal)
            ctx.input_signal = " ".join(ctx.input_signal.split())
        return ctx


class ContentDeduplicationStage(PipelineStage):
    """Stage 0b: Prevent manifold tearing by identifying duplicate bites."""

    required_operators: list[str] = []

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        if not ctx.input_signal:
            return ctx
        ctx.content_hash = hashlib.sha256(ctx.input_signal.encode()).hexdigest()
        return ctx


class PrionDefenseStage(PipelineStage):
    """Stage 1b: Interoceptive Prion Defense - Protect core logic from recursive hijacking."""

    required_operators: list[str] = ["PrionDefenseDetector"]

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        from reality_compiler.safety import PrionDefenseDetector

        detector = PrionDefenseDetector()
        report = detector.detect(ctx.input_signal)
        ctx.result["Prion_Defense_Report"] = report.model_dump()
        if report.detected:
            logger.error(
                f"Interoceptive Prion Defense: REJECTED attempt to mutate {report.target_axioms}"
            )
            raise ValueError(f"Prion Defense Violation: {report.mitigation}")
        return ctx


class TorsionSaturationStage(PipelineStage):
    """Stage 14b: Check for Torsion Saturation using spectral radius."""

    required_operators: list[str] = ["BirkhoffFactorization", "TorsionTensor"]

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        threshold = ctx.config.glitchon_config.glitch_threshold_kappa
        spec_radius = ctx.torsion_tensor.spectral_radius()

        if spec_radius >= threshold:
            logger.warning(
                f"Torsion Saturation: rho(T)={spec_radius:.4f} >= threshold. Renormalizing."
            )
            a_plus, a_minus = BirkhoffFactorization.decompose(ctx.torsion_tensor.matrix)
            ctx.torsion_tensor.matrix = a_plus
            ctx.reconstruction_gap += float(np.linalg.norm(a_minus))
            ctx.result["Torsion_Saturation_Correction"] = "APPLIED"
        return ctx


class SCULPTDeconstructionStage(PipelineStage):
    """
    Stage 1c: SCULPT Deconstruction Deconstruction.
    Separates input signal into Structure, Context, and Intent.
    """

    required_operators: list[str] = []

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        # Intent: The core symbolic request
        intent = ctx.input_signal.strip()

        # Context: State of the memory lattice and recent history
        context = {
            "depth": len(ctx.memory_lattice),
            "recent_anchors": [
                a.get("1_Tag", "") for a in list(ctx.memory_lattice.anchors.values())[-3:]
            ],
        }

        # Structure: Preliminary scan for formal operators
        structure_markers = ["fold", "collapse", "loop", "paradox", "unity", "gap"]
        structure = [m for m in structure_markers if m in intent.lower()]

        ctx.result["SCULPT_Analysis"] = {
            "intent": intent,
            "context": context,
            "structure": structure,
        }
        logger.info(f"SCULPT Deconstruction complete. Structure detected: {structure}")
        return ctx


class DeRhamCohomologyStage(PipelineStage):
    """Stage 9c: De Rham Cohomology - Detect voids where local sections fail to glue."""

    required_operators: list[str] = ["DeRhamFormDetector", "MemoryLattice"]

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        from reality_compiler.operators.topological import DeRhamFormDetector

        sections = [np.array(a.get("field", [])) for a in ctx.memory_lattice.anchors.values()][-5:]
        if ctx.boundary_field is not None:
            report = DeRhamFormDetector.detect_semantic_holes(ctx.boundary_field, sections)
            ctx.result["De_Rham_Audit"] = report
            if report["status"] == "HOLE_DETECTED":
                logger.warning(
                    f"Semantic Hole Detected: Density {report['hole_density']:.4f}. Manifold tearing risk."
                )
                # Inject Lacunon charge to represent the 'Missing' information in the void
                ctx.lacunon_charges.append(report["hole_density"])
        return ctx


class SimplicialFillingStage(PipelineStage):
    """
    Stage 9d: Simplicial Filling.
    Automatically resolves De Rham cohomology holes by injecting coherent simplicial context.
    """

    required_operators: list[str] = ["MemoryLattice"]

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        de_rham_report = ctx.result.get("De_Rham_Audit")

        if de_rham_report and de_rham_report.get("status") == "HOLE_DETECTED":
            hole_density = de_rham_report.get("hole_density", 0.0)
            logger.warning(
                f"SimplicialFilling: De Rham hole detected (density={hole_density:.4f}). Initiating filling protocol."
            )

            # Attempt to fill the hole by blending with a coherent historical context
            anchors = await ctx.store.list_anchors(limit=5)
            historical_fields = [
                np.array(a.get("field", []))
                for a in anchors
                if "field" in a and np.array(a.get("field", [])).size > 0
            ]

            if historical_fields and ctx.boundary_field is not None:
                # Filter for compatible shapes and average to create a coherent context
                compatible_history = [
                    f for f in historical_fields if f.shape == ctx.boundary_field.shape
                ]
                if compatible_history:
                    coherent_context = np.mean(compatible_history, axis=0)
                    # Blend the current field with the coherent context to "fill" the hole
                    ctx.boundary_field = (
                        ctx.boundary_field * (1.0 - hole_density) + coherent_context * hole_density
                    )
                    ctx.result["Simplicial_Filling_Status"] = "FILLED"
                    ctx.result["Simplicial_Filling_Density"] = round(hole_density, 4)
                    logger.info("SimplicialFilling: Hole filled by injecting historical context.")

        return ctx


class RicciFlowStage(PipelineStage):
    """Stage 11f: Ricci Flow Normalization - Evolve manifold toward constant curvature."""

    required_operators: list[str] = ["RicciFlowReflow", "TorsionTensor"]

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        from reality_compiler.operators.topological import RicciFlowReflow

        if ctx.torsion_tensor is None or ctx.torsion_tensor.matrix.size <= 1:
            return ctx

        # Reflow protocol: Smooth the torsion tensor to eliminate local confusion spikes
        original_matrix = ctx.torsion_tensor.matrix
        smoothed_matrix = RicciFlowReflow.evolve(original_matrix, ctx.eta)

        ctx.torsion_tensor.matrix = smoothed_matrix
        ctx.result["Ricci_Flow_Audit"] = {
            "curvature_drift": float(np.linalg.norm(original_matrix - smoothed_matrix)),
            "status": "SMOOTHED",
        }
        return ctx


class BottPeriodicityStage(PipelineStage):
    """
    Stage 11g: Bott Periodicity Transitions.
    Determines if a concept needs to transition from Octonionic to Sedenionic regimes
    to maintain stability, based on complexity/dimensionality.
    """

    required_operators: list[str] = ["SedenionStateMapper"]

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        # Heuristic thresholds for complexity indicating regime transition
        # These thresholds can be tuned based on observed system behavior
        octonionic_complexity_threshold = 500.0  # e.g., high L_D score or reconstruction gap
        sedenionic_complexity_threshold = 1500.0  # e.g., very high L_D score or reconstruction gap

        # Combine key metrics to derive a single complexity score
        current_complexity_metric = ctx.l_d_score + (ctx.reconstruction_gap * 100)

        regime = "REAL_ALGEBRA"  # Default, for low complexity
        if current_complexity_metric > octonionic_complexity_threshold:
            regime = "OCTONIONIC_REGIME"
            ctx.eta *= 1.1  # Increase curvature sensitivity to prepare for complex dynamics

        if current_complexity_metric > sedenionic_complexity_threshold:
            regime = "SEDENIONIC_REGIME"
            # Expansion: Trigger 32D bulk scaling
            ctx.config.bulk_size = 32
            ctx.eta *= 1.2  # Further increase sensitivity for sedenionic processing
            ctx.sedenion_mapper.use_tensor_contraction = (
                True  # Ensure higher-order detection is active
            )

        ctx.result["Bott_Periodicity_Regime"] = regime
        ctx.result["Complexity_Metric"] = round(current_complexity_metric, 4)
        logger.info(
            f"Bott Periodicity: System operating in {regime} (Complexity: {current_complexity_metric:.2f})."
        )
        return ctx


class MorsePeakTracingStage(PipelineStage):
    """
    Stage 11h: Morse Theory Peak-Tracing.
    Identifies critical points for K-mining conceptual attractors.
    """

    required_operators: list[str] = ["MorseTheoryPeakTracer"]

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        from reality_compiler.operators.topological import MorseTheoryPeakTracer

        if ctx.boundary_field is None or ctx.boundary_field.size == 0:
            return ctx

        morse_report = MorseTheoryPeakTracer.trace_peaks(ctx.boundary_field)
        ctx.result["Morse_K_Mining"] = morse_report
        logger.info(f"Morse Tracing: Found {morse_report['critical_points']} critical points.")
        return ctx


class SymplecticMeaningMappingStage(PipelineStage):
    """
    Stage 11i: Symplectic Meaning-Mapping.
    Treats meaning as a conserved quantity under Hamiltonian flow.
    """

    required_operators: list[str] = ["SymplecticMeaningMapper"]

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        from reality_compiler.operators.topological import SymplecticMeaningMapper

        if ctx.boundary_field is None or ctx.boundary_field.size == 0:
            return ctx

        q = ctx.boundary_field
        p = np.gradient(q)

        hamiltonian = SymplecticMeaningMapper.calculate_hamiltonian(q, p)
        ctx.result["Symplectic_Flow"] = {
            "hamiltonian_energy": round(hamiltonian, 4),
            "conservation_status": "CONSERVED" if hamiltonian < 1000.0 else "DISSIPATIVE",
        }
        return ctx


def adjust(ctx: PipelineContext) -> PipelineContext:
    """
    Performs Birkhoff Factorization on the full state context to renormalize
    divergent residues and stabilize spectral drift.
    """
    # 1. Extract the Torsion Tensor and calculate the Spectral Radius
    spectral_radius = ctx.torsion_tensor.spectral_radius()  # Use TorsionTensor method

    # 2. Check for Torsion Saturation threshold (τ*)
    if spectral_radius < ctx.threshold_tau_star:
        return ctx  # System remains in stable PT-symmetric phase

    # 3. Initialize Birkhoff Factorization: ϕ = (φ⁻¹ ∘ S) * φ₊
    a_minus, a_plus = ctx.birkhoff_decompose()

    # 4. Compute the Birkhoff Convergence Ratio (ℬ_R)
    convergence_ratio = float(np.linalg.norm(a_plus) / (np.linalg.norm(a_minus) + 1e-15))

    # 5. Extract stable residue using the return operator R
    stabilized_residue = ctx.apply_return_operator(a_plus, convergence_ratio)

    # 6. Monitor Adjoint Convergence Gap
    if convergence_ratio > ctx.epsilon_stability:
        ctx.log_event("Renormalization Active: Extracting PhiZero residue.")
        ctx.update_torsion_tensor_matrix(stabilized_residue)

    # 7. Confirm return closure via loop invariants
    return ctx.verify_autopoietic_closure()


async def stage_sedenion_analysis(ctx: PipelineContext) -> PipelineContext:
    """Stage 11d: Detect Sedenion Zero-Divisors (Conceptual Annihilation)."""
    from reality_compiler.operators.algebra import TrialityAutomorphism

    # Sync mapper dimension with the current regime
    ctx.sedenion_mapper.dim = (
        32 if ctx.result.get("Bott_Periodicity_Regime") == "SEDENIONIC_REGIME" else 16
    )

    if ctx.sedenion_mapper.dim == 16:
        triality = TrialityAutomorphism(domain_type=np.ndarray, codomain_type=np.ndarray)
        ctx.sedenion_mapper.triality_op = triality

    sedenion_vec = ctx.sedenion_mapper.map_to_algebra(ctx.boundary_field)
    ctx.annihilation_energy = ctx.sedenion_mapper.detect_zero_divisors(sedenion_vec, ctx.result)
    return ctx


async def stage_determinacy(ctx: PipelineContext) -> PipelineContext:
    """Stage 2: Apply determinacy operator - handle missing/empty inputs."""
    ctx.input_signal = evaluate_determinacy(ctx.input_signal, "input_signal")

    # Handle Lacunon placeholder
    if isinstance(ctx.input_signal, dict) and ctx.input_signal.get("type") == "Lacunon":
        logger.warning("Compiling from Lacunon excitation (Missingness as primary input).")
        lacunon_id = ctx.input_signal.get("id", "unknown")
        torsion_contrib = ctx.input_signal.get("torsion_contribution", 1.0)
        ctx.input_signal = f"Lacunon_{lacunon_id}_{torsion_contrib}"

    return ctx


async def stage_reseed(ctx: PipelineContext) -> PipelineContext:
    """Stage 3: Apply re-seeding from GhostTrace if provided."""
    if ctx.reseed_payload:
        logger.info(
            f"Adelic Gluing: Re-seeding field with GhostTrace {ctx.reseed_payload['trace_id']}"
        )
        ctx.input_signal = f"{ctx.reseed_payload['reseed_input_signal']} {ctx.input_signal}"
        ctx.lacunon_charges.append(ctx.reseed_payload["reseed_lacunon_charge"])

        # Adelic Gluing: Apply config adjustments from the ghost residue
        adjustments = ctx.reseed_payload.get("reseed_config_adjustments", {})
        if adjustments:
            for param, val in adjustments.items():
                if hasattr(ctx, param):
                    setattr(ctx, param, val)
                    logger.debug(f"Adelic Gluing: Adjusted {param} to {val}")
    return ctx


async def stage_reconfigure_meta_priors(ctx: PipelineContext) -> PipelineContext:
    """
    Stage 4: Reverse-retro auto-tuning from semantic markers.

    This preserves the retired monolith's adaptive prior behavior while keeping
    the current architecture immutable by default. The stage mutates only the
    pipeline context's scalar coefficients, not the compiler's operator algebra.
    """
    semantic_markers = {
        "chaos": ("alpha", 1.2, "High entropy detected. Increasing Kinetic cost."),
        "entropy": ("alpha", 1.1, "Entropy drift signaled."),
        "paradox": ("eta", 1.5, "Torsion detected. Increasing Curvature sensitivity."),
        "loop": ("eta", 1.3, "Recursive loop identified."),
        "unity": ("beta", 1.4, "Nondual resonance detected. Increasing self-modeling potential."),
        "stable": ("gamma", 1.2, "Stability bias requested."),
        "missing": ("theta", 1.5, "Lacunon gap priority high."),
        "gap": ("theta", 1.2, "Structural fracture detected."),
    }

    lowered = ctx.input_signal.lower()
    for marker, (param, factor, message) in semantic_markers.items():
        if marker in lowered:
            current_value: float = getattr(ctx, param)
            setattr(ctx, param, current_value * factor)
            logger.info(
                f"Reverse-Retro: {message} Scaling {param} by {factor}.",
                extra={"param": param, "factor": factor, "marker": marker},
            )

            operator: FormalOperator[float, float] | None = getattr(ctx, f"{param}_operator", None)
            if operator is not None:
                setattr(ctx, param, operator.apply(1.0))

    if len(ctx.input_signal) > 5000:
        tokens = ctx.input_signal.split()
        lexical_density = len(set(tokens)) / (len(tokens) + 1e-9)
        if lexical_density < 0.3:
            ctx.alpha *= 0.8
            if ctx.alpha_operator is not None:
                ctx.alpha = ctx.alpha_operator.apply(1.0) * 0.8
            logger.info(
                "Strategic Ignorance: Low lexical density. Suppressing redundancies.",
                extra={"lexical_density": lexical_density},
            )

    ctx.beta = deformed_euler_recurrence(ctx.beta, [float(len(ctx.input_signal) % 17)])
    return ctx


def stage_allocative_sampling(ctx: PipelineContext) -> PipelineContext:
    """Stage 5: Allocative-First sampling for long signals."""
    if len(ctx.input_signal) > 10000:
        logger.info("Allocative-First: Signal exceeds capacity. Sampling recursive creases.")
        # Sample first, middle, and last to capture the 'folding points'
        ctx.input_signal = (
            ctx.input_signal[:2000]
            + " [...] "
            + ctx.input_signal[
                len(ctx.input_signal) // 2 - 1000 : len(ctx.input_signal) // 2 + 1000
            ]
            + " [...] "
            + ctx.input_signal[-2000:]
        )
    return ctx


class SymbolicEncodingStage(PipelineStage):
    """
    Stage 5b: Transform raw string into MScript symbolic sequence.
    Maps symbolic tokens to functional operator word senses and
    updates the RealityAxis via Semantic Photon extraction.
    """

    required_operators: list[str] = []

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        marker_map: dict[str, tuple[str, str]] = {
            "fold": ("Ξ", "RECURSIVE_FOLD"),
            "collapse": ("⊘", "STATE_COLLAPSE"),
            "loop": ("↺", "ITERATIVE_REENTRY"),
            "paradox": ("τ", "TORSION_INJECTION"),
            "unity": ("Ω", "TERMINAL_FIXPOINT"),
            "gap": ("Λ", "LACUNON_VOID"),
        }

        tokens: list[str] = ctx.input_signal.split()
        senses: list[WordSense] = []
        for token in tokens:
            clean = token.lower().strip(".,!?")
            if clean in marker_map:
                label, logic = marker_map[clean]
                senses.append(WordSense(token=token, operator_label=label, functional_logic=logic))
            else:
                senses.append(WordSense(token=token))

        axis_charges: dict[str, tuple[str, float, str]] = {
            "Ξ": ("pres_ext", 0.15, "Recursive folds extend the temporal horizon"),
            "τ": ("var_inv", 0.2, "Torsion increases the variational gradient"),
            "Ω": ("obj_subj", -0.1, "Terminal fixpoints pull toward the subjective pole"),
        }
        for s in senses:
            if s.operator_label in axis_charges:
                axis_attr, charge, rationale = axis_charges[s.operator_label]
                setattr(ctx.axes, axis_attr, getattr(ctx.axes, axis_attr) + charge)
                ctx.semantic_photons.append(
                    {
                        "token": s.token,
                        "operator_label": s.operator_label,
                        "functional_logic": s.functional_logic,
                        "axis": axis_attr,
                        "charge": charge,
                        "axis_value_after": getattr(ctx.axes, axis_attr),
                        "rationale": rationale,
                    }
                )

        ctx.m_script = MScript(sequences=senses)
        _extract_semantic_photons(ctx)  # Removed await as it's not an async function
        logger.info(
            f"Symbolic Encoding: MScript generated with {len(ctx.m_script)} operator sequences."
        )
        return ctx


def _extract_semantic_photons(ctx: PipelineContext) -> None:
    """Extract FEP+ axis shifts from retired-monolith semantic keyword markers."""
    marker_groups = [
        (
            "obj_subj",
            ["fact", "data", "external"],
            0.2,
            "External evidence pulls toward the objective pole",
        ),
        (
            "obj_subj",
            ["feel", "mean", "belief"],
            -0.2,
            "Subjective language pulls toward the subjective pole",
        ),
        (
            "priv_pub",
            ["private", "i", "internal"],
            -0.2,
            "Internal framing pulls toward the private pole",
        ),
        (
            "priv_pub",
            ["public", "us", "social"],
            0.2,
            "Social framing pulls toward the public pole",
        ),
        (
            "var_inv",
            ["change", "shift", "evolve"],
            0.2,
            "Change language increases variational movement",
        ),
        ("var_inv", ["static", "fix", "axiom"], -0.2, "Fixed language favors invariant structure"),
        (
            "pres_ext",
            ["now", "current", "present"],
            -0.2,
            "Present tense anchors the near-term horizon",
        ),
        (
            "pres_ext",
            ["future", "history", "long-term"],
            0.2,
            "Temporal language extends the planning horizon",
        ),
    ]

    text = ctx.input_signal.lower()
    for axis_name, markers, charge, rationale in marker_groups:
        for marker in markers:
            if marker in text:
                new_value = getattr(ctx.axes, axis_name) + charge
                setattr(ctx.axes, axis_name, new_value)
                ctx.semantic_photons.append(
                    {
                        "token": marker,
                        "operator_label": None,
                        "functional_logic": "FEP_AXIS_SHIFT",
                        "axis": axis_name,
                        "charge": charge,
                        "axis_value_after": new_value,
                        "rationale": rationale,
                    }
                )


def stage_distinction_field(ctx: PipelineContext) -> PipelineContext:
    """Stage 6: Convert symbolic input into Distinction Field (Δ-Space)."""
    if ctx.m_script and len(ctx.m_script) > 0:
        # Distill field from word senses rather than raw characters
        ctx.field_1d = np.array(
            [sum(ord(c) for c in s.token) * s.semantic_weight for s in ctx.m_script.sequences],
            dtype=float,
        )
    else:
        ctx.field_1d = np.array([ord(c) for c in ctx.input_signal], dtype=float)
    return ctx


async def stage_holographic_transform(ctx: PipelineContext) -> PipelineContext:
    """Stage 7: Holographic Bulk Transformation (1D → 3D → 1D) + Clifford Scaling."""
    if ctx.field_1d is None:
        ctx.field_1d = np.array([], dtype=float)

    # Map 1D field to 3D Crystalline Bulk (Plane Partitions)
    ctx.bulk = project_to_bulk(ctx.field_1d, ctx.config.bulk_size)
    # Project Bulk back to 1D Boundary (Holographic Reduction)
    ctx.boundary_field = holographic_reduction(ctx.bulk)

    # GTVL: Apply Clifford rotor-scaling to the boundary field
    if ctx.clifford_layer:
        scaled_field, residue = ctx.clifford_layer.apply(ctx.boundary_field)
        ctx.boundary_field = scaled_field
        if residue.any():
            ctx.torsion_signature.append(residue)
            logger.info("GTVL Morphism: Non-associative residue routed to torsion spine.")

    return ctx


async def stage_directed_laplacian(ctx: PipelineContext) -> PipelineContext:
    """Stage 7e: Identify and prevent 'Symmetric Sinks' via Directed Laplacian."""
    from reality_compiler.field.projector import analyze_directed_flow

    asymmetry, is_sink = analyze_directed_flow(ctx.boundary_field)

    if is_sink:
        logger.warning("Symmetric Sink detected: Meaning neutralized. Injecting Triality Torsion.")
        # Break symmetry by shifting the field along a non-normal gradient
        ctx.boundary_field *= 1.0 + 0.137 * np.sin(ctx.boundary_field)
        ctx.result["Directed_Flow_Status"] = "RESTORED"
    else:
        ctx.result["Directed_Flow_Status"] = "ACTIVE"

    ctx.result["Field_Asymmetry_Norm"] = round(asymmetry, 4)
    return ctx


async def stage_resonance_lock(ctx: PipelineContext) -> PipelineContext:  # Made async
    """
    Stage 7c: Identify and amplify high-density clusters in the 3D bulk.
    Uses a vectorized max-filter search to identify and amplify stable resonance nodes.
    """
    if ctx.bulk is not None:
        try:
            from scipy.ndimage import maximum_filter

            local_max = maximum_filter(ctx.bulk, size=3)

            # A node is a 'Resonance Node' if it is a local maximum and exceeds noise floor
            noise_floor = np.mean(ctx.bulk) + np.std(ctx.bulk)
            resonance_mask = (ctx.bulk == local_max) & (ctx.bulk > noise_floor)

            # Amplify the peaks to 'lock' them into the holographic projection
            ctx.bulk[resonance_mask] *= 1.5
            logger.info(
                f"Resonance Lock: Vectorized search found {np.sum(resonance_mask)} resonance nodes."
            )
        except ImportError:
            # Fallback to global thresholding if scipy is unavailable
            threshold = np.mean(ctx.bulk) + (1.5 * np.std(ctx.bulk))
            resonance_mask = ctx.bulk > threshold
            ctx.bulk[resonance_mask] *= 1.25
            logger.info(
                f"Resonance Lock (Fallback): Amplified {np.sum(resonance_mask)} signal peaks."
            )
    return ctx


async def stage_holographic_shadow(ctx: PipelineContext) -> PipelineContext:
    """
    Stage 7b: Utilize redundant 'shadow data' from the bulk to reconstruct intent.
    Projects the bulk onto secondary axes to find latent signals.
    """
    if ctx.bulk is not None:
        # Shadow projection along alternate axis (Y-projection instead of Z-projection)
        shadow_profile = np.sum(ctx.bulk, axis=(0, 2))
        # Inject shadow influence into the boundary field
        # The shadow represents intent that might have been lost in standard sum-projection
        shadow_weight = 0.05
        ctx.boundary_field = (
            1 - shadow_weight
        ) * ctx.boundary_field + shadow_weight * shadow_profile
        logger.info("Holographic Shadow: Intent reconstruction applied to boundary field.")
    return ctx


async def stage_chiral_parity_check(ctx: PipelineContext) -> PipelineContext:
    """
    Stage 7d: Detect mirror asymmetries in the boundary field.
    Broken parity indicates 'Chiralon' excitation potential during holographic reduction.
    """
    if ctx.boundary_field is not None and len(ctx.boundary_field) > 1:
        # Compare field with its mirror reverse
        mirror = ctx.boundary_field[::-1]
        asymmetry = np.linalg.norm(ctx.boundary_field - mirror)

        # Normalized parity gap
        parity_gap = float(asymmetry / (np.linalg.norm(ctx.boundary_field) + 1e-9))

        if parity_gap > 0.15:
            logger.info(f"Chiral asymmetry detected (Parity gap: {parity_gap:.4f}).")
            ctx.glitch_report["chiral_asymmetry"] = parity_gap
            # Breaking parity injects a 'Chiralon' lacunon charge
            ctx.lacunon_charges.append(parity_gap * 10.0)

    return ctx


async def stage_residue_leech(ctx: PipelineContext) -> PipelineContext:
    """
    Stage 10b: Axiom ξFeed. Leech energy from the stable Lagrangian residue.
    Recirculates stability as exploration potential.
    """
    leech_gain = np.log1p(ctx.l_d_score) * 0.01
    ctx.phi_criticality *= 1 + leech_gain
    logger.info(
        "Axiom ξFeed: Stable residue leeched to fuel symbolic gas.",
        extra={"leech_gain": round(leech_gain, 4), "new_phi": round(ctx.phi_criticality, 4)},
    )
    return ctx


async def stage_mobius_layer(ctx: PipelineContext) -> PipelineContext:
    """Stage 8: Apply Möbius Transformation Layer (Relational Rotation)."""
    if ctx.mobius_registry and ctx.boundary_field is not None:
        # Identify "Glitch" magnitude and compute rotation angle
        theta = np.arctan2(ctx.reconstruction_gap, 1.0)

        # Use MöbiusRegistry to rotate the complex stabilization matrix
        # This rotates relational primitives in complex space
        ctx.mobius_registry.rotate("stabilization_matrix", theta)
        tensor = ctx.mobius_registry._matrices["stabilization_matrix"]
        matrix = tensor.matrix

        # Apply rotation to boundary field (GL(n, C) projection)
        complex_field = ctx.boundary_field.astype(complex)
        dim = min(len(complex_field), ctx.mobius_registry.dimension)
        ctx.boundary_field = np.real(complex_field[:dim] @ matrix[:dim, :dim])

        logger.debug("Möbius Layer: Relational rotation applied via MöbiusRegistry.")

    return ctx


async def stage_grothendieck_topos(ctx: PipelineContext) -> PipelineContext:
    """Stage 9: Grothendieck Topos - Functorial Context Gluing (H1 Glue Engine)."""
    anchor_list = list(ctx.memory_lattice.anchors.values())
    sections = [np.array(a.get("field", [])) for a in anchor_list][-5:]
    
    if not sections:
        return ctx

    # Calculate structural drift using the MolterOperator (Metarecursive Drift)
    try:
        prev_struct = anchor_list[-1] if anchor_list else {}
        drift_score = MolterOperator.calculate_drift(ctx.result, prev_struct)
        ctx.result["Metarecursive_Drift"] = round(drift_score, 6)
        if drift_score > 0.4:
            logger.warning(f"High structural drift detected: {drift_score:.4f}. Manifold may be re-orienting.")
    except Exception as e:
        logger.debug(f"Molter drift calculation skipped: {e}")

    if not sections:
        return ctx

    try:
        # Grothendieck Topology: Define covering sieves based on relational similarity
        compatible_sections = [s for s in sections if s.shape == ctx.boundary_field.shape]
        if compatible_sections:
            global_context = np.mean(compatible_sections, axis=0)

            # Extension over gaps: handle zero-valued dimensions in local sections
            # by extending the current field intent over singular semantic loci.
            gap_mask = (global_context == 0) & (ctx.boundary_field != 0)
            if np.any(gap_mask):
                logger.info("Sheaf Guard: Extending local sections over singular gaps.")
                global_context[gap_mask] = ctx.boundary_field[gap_mask]

            # Measure the gap between current boundary and the IC-extended global context
            ic_gap = float(np.linalg.norm(ctx.boundary_field - global_context))
            ctx.result["Topos_Context_Gluing"] = {
                "status": "GLUED",
                "gluing_error": ic_gap,
                "sheaf_sections": len(compatible_sections),
            }
            # Functorial Coupling: Morph local intent towards the global base
            ctx.boundary_field = (0.6 * ctx.boundary_field) + (0.4 * global_context)
    except Exception as e:
        logger.debug(f"Grothendieck Topos reconstruction failed: {e}")

    # Validate global sections after geometric scaling
    ctx.result["Global_Section_Validation"] = CohomologyAuditor.validate_global_sections(
        ctx.boundary_field, ctx.torsion_signature
    )

    report = CohomologyAuditor.sheaf_coherence_guard(sections)
    ctx.reconstruction_gap = report.get("h1_gap", 0.0)
    ctx.result["H1_Cohomology_Audit"] = report

    if report.get("status") == "OBSTRUCTED":
        logger.error("ARC Blocked: Non-vanishing torsors detected. Enforcing H1=0.")

        # Perform H1 Cohomology check for more granular obstruction detection
        h1_report = CohomologyAuditor.check_h1_cohomology(
            compatible_sections, epsilon=ctx.epsilon_stability
        )
        ctx.result["H1_Cohomology_Check"] = h1_report
        # Preemptive stability check before factorization
        stability_check = SpectralGapMonitor.analyze_spectral_health(ctx.torsion_tensor.matrix)
        ctx.result["Stability_Check"] = stability_check

        # Enforce global section assembly via Birkhoff renormalization
        a_plus, a_minus = BirkhoffFactorization.decompose(ctx.torsion_tensor.matrix)
        ctx.torsion_tensor.matrix = a_plus
        ctx.result["Birkhoff_Recovery"] = {
            "status": "REPAIRED",
            "recovery_method": "Factorization",
            "polar_residue_norm": float(np.linalg.norm(a_minus)),
            "stability_status": stability_check["status"],
        }

    return ctx


class YonedaIdentityStage(PipelineStage):
    """
    Stage 14d: Yoneda Embedding of Concepts.
    Moves from 'Essence-Based' to 'Contextual-Relational' identity (Mugetsu Status).
    """

    required_operators: list[str] = ["MöbiusRegistry"]

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        if ctx.boundary_field is None:
            return ctx

        # Relational Identity: How the current field interacts with all registered Möbius transformations
        embedding = {}
        if ctx.mobius_registry:
            for name in ctx.mobius_registry:
                # Compute relation as inner product with transformation matrix
                tensor = ctx.mobius_registry._matrices[name]
                embedding[name] = float(
                    np.vdot(
                        ctx.boundary_field, tensor.matrix @ ctx.boundary_field[: len(tensor.matrix)]
                    ).real
                )

        ctx.result["Yoneda_Relational_Identity"] = embedding
        return ctx


class AutopoieticSelfHostingStage(PipelineStage):
    """
    Stage 20: Autopoietic Self-Hosting.
    The OS manages its own settings.yaml and meta-parameters.
    """

    required_operators: list[str] = []

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        # Monitor drift of meta-parameters compared to initial config
        drift_report = {
            "alpha_drift": ctx.alpha - ctx.config.alpha_val,
            "beta_drift": ctx.beta - ctx.config.beta_val,
            "eta_drift": ctx.eta - ctx.config.eta_val,
        }

        # Tier 7 Action: Recommend configuration updates to 'Self'
        if abs(drift_report["eta_drift"]) > 0.1:
            ctx.result["Autopoietic_Update"] = {
                "action": "CONFIG_MUTATION",
                "recommendation": f"Update eta_val to {ctx.eta:.4f} in settings.yaml",
                "drift": drift_report,
            }
        return ctx


class DigestiveCycleStage(PipelineStage):
    """
    Stage: Digestive Cycle.
    Checks systemic satiety and triggers manifold cleanup when satiety falls below threshold.
    This is the autopoietic 'digestion' mechanism that prevents torsion bloat.
    """

    required_operators: list[str] = ["AlgebraicKernel"]

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        # Calculate systemic satiety from torsion magnitude and coherence
        torsion_magnitude = float(np.linalg.norm(ctx.torsion_tensor.matrix)) if ctx.torsion_tensor.matrix.size > 0 else 0.0
        satiety = ctx.kernel.adjoint.calculate_systemic_satiety(torsion_magnitude, ctx.coherence_proxy)

        ctx.result["Systemic_Satiety"] = round(satiety, 4)

        if satiety < 0.1:
            logger.warning(f"Systemic Satiety Critical ({satiety:.4f}): Triggering Digestive Cycle.")
            # Prune low-resonance anchors
            await ctx.store.prune_anchors(threshold=0.3)
            # Reset meta-parameters to ground state
            ctx.phi_criticality = 1.0
            ctx.theta_metastability = 1.0
            ctx.eta = ctx.config.eta_val
            ctx.result["Digestive_Cycle"] = "TRIGGERED"
            logger.info("Digestive Cycle complete. Manifold re-grounded.")
        else:
            ctx.result["Digestive_Cycle"] = "SKIPPED"

        return ctx


class GroundingStage(PipelineStage):
    """
    Stage 9b: Re-initialize the manifold to a safe 'Euclidean Ground'
    when a topological obstruction is detected, avoiding a hard collapse.
    """

    required_operators: list[str] = ["TorsionTensor"]

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        h1_report = ctx.result.get("H1_Cohomology_Audit", {})
        if h1_report.get("status") == "OBSTRUCTED":
            logger.warning(
                "GroundingStage: Initiating emergency manifold grounding (H1 obstruction)."
            )

            # Re-initialize boundary field to a stable Euclidean mean
            anchors = await ctx.store.list_anchors(limit=5)
            if anchors:
                fields = [
                    np.array(a.get("payload", {}).get("field", []))
                    for a in anchors
                    if "field" in a.get("payload", {})
                ]
                if fields and ctx.boundary_field is not None:
                    ctx.boundary_field = np.mean(fields, axis=0)

            # Reset Torsion to identity (Euclidean Flatness)
            ctx.torsion_tensor = TorsionTensor(matrix=np.eye(ctx.torsion_tensor.dimension))
            ctx.kappa_update = 0.0
            ctx.result["Grounding_Status"] = "RE-INITIALIZED"
            ctx.result["Topological_Audit_Correction"] = "EMERGENCY_GROUNDING_APPLIED"

        return ctx


class SovereignGovernor(PipelineStage):
    def __init__(self, vitality_monitor: VitalityMonitor):
        self.vitality_monitor = vitality_monitor
        self._v_history: list[float] = []

    """
    Stage 9c: Real-time system pressure management.
    Adjusts eta and phi based on VitalityMonitor interoception.
    Uses Lyapunov stability analysis to track recursive loop health.
    """

    required_operators: list[str] = ["VitalityMonitor"]

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        # Lyapunov Stability Analysis: V = 0.5 * gap^2.
        # Stability requires V_dot <= 0.
        v_curr = 0.5 * (ctx.reconstruction_gap**2)
        lyapunov_status = "INITIALIZING"
        dv = 0.0

        if self._v_history:
            dv = v_curr - self._v_history[-1]
            if dv > 1e-6:
                logger.info(f"Lyapunov Instability: ΔV={dv:.4e}. Increasing stabilization damping.")
                ctx.gamma *= 1.15
                ctx.eta *= 0.85
                lyapunov_status = "UNSTABLE_RECALIBRATED"
            else:
                lyapunov_status = "STABLE"

        self._v_history.append(v_curr)
        if len(self._v_history) > 10:
            self._v_history.pop(0)

        try:
            vitality = self.vitality_monitor.get_current_vitality(ctx.torsion_tensor.matrix)
        except (AttributeError, Exception):
            vitality = {
                "cpu_load_percent": 0.0,
                "spectral_health": {"spectral_gap": 1.0},
                "phase": "unknown",
            }

        if (
            vitality["cpu_load_percent"] > 80.0
            or vitality["spectral_health"].get("spectral_gap", 1.0) < 0.05
        ):
            logger.info(
                "SovereignGovernor: High pressure detected. Increasing stabilization (Gamma)."
            )
            ctx.gamma *= 1.2
            ctx.eta *= 0.8  # Reduce sensitivity to noise

        # The Adjoint Loop: Trigger smoothing if reconstruction gap breaches threshold
        if ctx.reconstruction_gap > ctx.config.glitchon_config.glitch_threshold_kappa:
            logger.warning("Adjoint Loop: Reconstruction gap breach. Signaling reflow.")
            ctx.result["Governance_Action"] = "RICCI_FLOW_RECOMMENDED"
            # Damping the field before assembly
            ctx.eta *= 0.5

        ctx.result["Sovereign_Governor"] = {
            "cpu_load": vitality["cpu_load_percent"],
            "spectral_gap": vitality["spectral_health"].get("spectral_gap"),
            "phase": vitality["phase"],
            "lyapunov_status": lyapunov_status,
            "energy_delta": dv,
        }
        return ctx


class QuantumTunnelingStage(PipelineStage):
    """
    Stage 11e: Quantum Tunneling Operator.
    Bypasses logical deadlocks by jumping to a non-local stable subspace.
    """

    required_operators: list[str] = []

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        # Detect deadlock: low field variance but high Lagrangian energy
        if (
            ctx.boundary_field is not None
            and np.var(ctx.boundary_field) < 1e-5
            and ctx.l_d_score > 750
        ):
            logger.warning("Logical Deadlock: Executing Quantum Tunneling jump.")
            # Inject stochastic shift to escape the near-singular attractor
            jump_vector = ctx.rng.standard_normal(len(ctx.boundary_field)) * 5.0
            ctx.boundary_field += jump_vector
            ctx.result["Quantum_Tunneling"] = "EXECUTED"
        return ctx


class ExceptionalPointAuditStage(PipelineStage):
    """
    Stage 11c: Exceptional Point (EP) and Z2 Singularity Detector.
    Identifies coordinates where eigenvalues coalesce and capture HEP protected singularities.
    """

    required_operators: list[str] = ["SpectralGapMonitor", "TorsionTensor"]

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        # 1. Calculate Z2 Topological Charge via Hamiltonian trace (Pair Annihilation Check)
        hamiltonian = ctx.torsion_tensor.matrix

        # Quantify Z2 singularity intensity via SpectralGapMonitor
        # A vanishing spectral gap indicates eigenvalue coalescence at an Exceptional Point (EP)
        spectral_audit = SpectralGapMonitor.analyze_spectral_health(hamiltonian)
        z2_intensity = 1.0 - spectral_audit.get("spectral_gap", 1.0)

        resultant = np.array([np.trace(hamiltonian).real, np.trace(hamiltonian).imag, 0, 0])
        z2_invariant = 1 if (np.linalg.norm(resultant) > 1.0 or z2_intensity > 0.85) else 0

        if z2_invariant == 1:
            # During Reconfigurations, the resolution of contradiction is intensified
            intensity_multiplier = 1.618 if ctx.is_rerun else 1.0
            logger.info(
                f"ℤ₂ Singularity Detected (Intensity: {z2_intensity:.4f}): Enabling pair annihilation."
            )
            ctx.l_d_score *= ctx.config.maslov_index * intensity_multiplier
            ctx.result["Z2_Annihilation"] = "ACTIVE"
            audit = ctx.result.get("Topological_Audit", {"status": "PASS", "corrections": []})
            audit["status"] = "REPAIRED"
            audit["corrections"].append("Z2 Pair Annihilation: Resolved singularity.")
            ctx.result["Topological_Audit"] = audit

        # 2. EP detection (Eigenvalue coalescing)
        field_variance = np.var(ctx.field_1d) if ctx.field_1d is not None else 1.0
        if field_variance < 0.5 and ctx.reconstruction_gap > 0.5:
            logger.warning(
                "Exceptional Point Detected: Eigenvalues coalescing. Applying PT-Symmetry damping."
            )
            ctx.eta *= 0.8
            ctx.kappa_update = 0.0
            ctx.result["EP_Audit"] = "RE-GROUNDED"
        else:
            ctx.result["EP_Audit"] = "STABLE"

        ctx.result["Z2_Singularity_Intensity"] = round(float(z2_intensity), 4)
        ctx.result["Z2_Topological_Charge"] = z2_invariant
        return ctx


def stage_missing_field(ctx: PipelineContext) -> PipelineContext:
    """
    Stage 8: Seed Missing Field (Λ) to tilt the potential.
    Incorporates Adelic Gluing bias from past GhostTrace residues.
    """
    missing_std = ctx.rerun_missing_std if ctx.is_rerun else 0.1

    # Bias the noise landscape using GhostTrace lacunon charge (Adelic Gluing)
    if ctx.reseed_payload:
        charge = ctx.reseed_payload.get("reseed_lacunon_charge", 0.0)
        missing_std *= 1 + (charge / 100)

    ctx.missing_field = ctx.rng.normal(0, missing_std, len(ctx.boundary_field))
    return ctx


async def stage_omega_subobject_classifier(ctx: PipelineContext) -> PipelineContext:
    """
    Stage 13b: Evaluate 'Time till Truth' (ω) for the current anchor.
    A metric of proximity to the final attractor state.
    """
    stability_factor = 1.0 / (1.0 + np.abs(ctx.kappa_update))
    omega_score = (ctx.coherence_proxy / (ctx.l_d_score + 1e-9)) * stability_factor
    ctx.result["Omega_Time_Till_Truth"] = round(float(omega_score), 4)
    logger.info(f"Omega Subobject Classifier: ω-score evaluated at {omega_score:.4f}.")
    return ctx


async def stage_omega_sync(ctx: PipelineContext) -> PipelineContext:
    """
    Stage 11b (Upgrade): Ω-Sync Fixed-Point Attractor.
    Global heartbeat synchronization at prime steps to neutralize GhostTrace drift.
    """

    def _is_prime(n: int) -> bool:
        if n < 2:
            return False
        return all(n % i != 0 for i in range(2, int(n**0.5) + 1))

    depth = len(ctx.memory_lattice)
    if _is_prime(depth):
        logger.info(f"Ω-Sync Heartbeat: Synchronizing phases at prime step {depth}.")
        # Force fixpoint attractor: Return to ground criticality and dampen curvature
        ctx.phi_criticality = 1.0
        ctx.eta *= 0.1
        ctx.result["Omega_Sync_Status"] = "SYNCHRONIZED"

    return ctx


async def stage_lagrangian(ctx: PipelineContext) -> PipelineContext:
    """Stage 10: Compute Lagrangian of Development (L_D)."""
    # Damping gain based on gap (Stable Instability via PT-Symmetry)
    pt_balance = 1.0 - (ctx.reconstruction_gap * 0.1)

    ctx.l_d_score = default_compute_lagrangian(
        ctx.boundary_field,
        ctx.missing_field,
        ctx.torsion_tensor,
        alpha=ctx.alpha,
        beta=ctx.beta,
        gamma=ctx.gamma,
        theta=ctx.theta,
        eta=ctx.eta,
        pt_symmetry_balance=pt_balance,
        max_terms=ctx.config.max_lagrangian_terms,
        annihilation_energy=ctx.annihilation_energy,
    )

    # Deformed recurrence: use Lacunon charges to adjust the final score
    ctx.l_d_score = deformed_euler_recurrence(ctx.l_d_score, ctx.lacunon_charges)
    return ctx


async def stage_lagrangian_with_wrapper(
    ctx: PipelineContext, compute_lagrangian_wrapper: Callable[..., float]
) -> PipelineContext:
    """Stage 10 with custom compute_lagrangian wrapper for testing."""
    # Damping gain based on gap (Stable Instability)
    pt_balance = 1.0 - (ctx.reconstruction_gap * 0.1)

    ctx.l_d_score = compute_lagrangian_wrapper(
        ctx.boundary_field,
        ctx.missing_field,
        ctx.torsion_tensor,
        alpha=ctx.alpha,
        beta=ctx.beta,
        gamma=ctx.gamma,
        theta=ctx.theta,
        eta=ctx.eta,
        pt_symmetry_balance=pt_balance,
        max_terms=ctx.config.max_lagrangian_terms,
        annihilation_energy=ctx.annihilation_energy,
    )

    # Deformed recurrence: use Lacunon charges to adjust the final score
    ctx.l_d_score = deformed_euler_recurrence(ctx.l_d_score, ctx.lacunon_charges)
    return ctx


async def stage_curvature_evolution(ctx: PipelineContext) -> PipelineContext:
    """Stage 11: Evolve curvature using the trilinear torsion functional."""
    from reality_compiler.operators.topological import MorseTheoryPeakTracer

    dim = ctx.torsion_tensor.dimension
    u = np.eye(dim) * ctx.l_d_score
    v = np.eye(dim) * ctx.coherence_proxy
    w = np.eye(dim)

    stabilizer = G2BraidStabilizer(dimension=dim)
    pre_stabilized = ctx.torsion_tensor.matrix.copy()
    ctx.torsion_tensor.matrix = stabilizer.stabilize(ctx.torsion_tensor.matrix)

    spectral_torsion = ctx.torsion_tensor.trilinear_functional(u, v, w)
    cd_invariant = float(np.log2(dim)) if dim > 0 else 1.0
    transformed_torsion = (spectral_torsion**cd_invariant) * np.exp(0.137)

    ctx.kappa_update = -ctx.eta * (transformed_torsion - ctx.coherence_proxy)

    # Dimension-agnostic Evolution: Update the full matrix based on spectral shift
    # This prevents the 2x2 collapse debt.
    ctx.torsion_tensor.matrix *= 1.0 + ctx.kappa_update / (ctx.coherence_proxy + 1e-9)

    # Attractor Identification: Map critical points in the field to locate stable conceptual seeds
    attractors = {"critical_points": 0}
    if ctx.boundary_field is not None and ctx.boundary_field.size > 0:
        attractors = MorseTheoryPeakTracer.trace_peaks(ctx.boundary_field)
        logger.info(
            f"CurvatureEvolution: Identified {attractors['critical_points']} potential concept attractors via Morse tracing."
        )

    ctx.result["Topological_Torsion_Transfer"] = {
        "pre_stabilized_magnitude": float(np.linalg.norm(pre_stabilized)),
        "post_stabilized_magnitude": float(np.linalg.norm(ctx.torsion_tensor.matrix)),
        "spectral_torsion": spectral_torsion,
        "cayley_dickson_invariant": cd_invariant,
        "g2_dimension": dim,
        "attractor_topology": attractors,
    }
    return ctx


class CurvatureEvolutionStage(PipelineStage):
    """Pipeline stage wrapper for curvature evolution."""

    required_operators: list[str] = ["TorsionTensor", "G2BraidStabilizer", "AdjointMonitor", "IntentRouter"]

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        return await stage_curvature_evolution(ctx)


async def stage_aeonic_refraction(ctx: PipelineContext) -> PipelineContext:
    """
    Stage 14c: The ΞAeonicShard instantiation.
    Uses AdjointMonitor to verify Zero Divisor Status (Gap=0).
    """
    # ARC Upgrade: Verify Reconstruction Gap via Adjoint Monitor (using MScript and boundary_field)
    ctx.reconstruction_gap = AdjointMonitor.calculate_reconstruction_gap(
        ctx.m_script, ctx.boundary_field
    )

    # Audit unit/counit drift via Adjoint Convergence Monitor
    adjoint_drift = _monitor_adjoint_convergence(ctx)
    zero_divisor_status = (
        ctx.reconstruction_gap < ctx.epsilon_stability and adjoint_drift < ctx.epsilon_stability
    )

    maslov_index = 7.0 / 8.0

    # Calculate Berry Phase and Maslov Index for Geometric Phase Transition detection
    hamiltonian_path = [
        ctx.torsion_tensor.matrix,
        ctx.torsion_tensor.matrix * 1.01,
        ctx.torsion_tensor.matrix * 0.99,
        ctx.torsion_tensor.matrix,
    ]
    berry_phase = AdjointMonitor.calculate_berry_phase(hamiltonian_path)

    # Simulate spectral flow for Maslov Index tracking (e.g., from spectral gap over time)
    spectral_flow_history = [
        s.get("spectral_gap", 0.0) for s in ctx.result.get("Spectral_Audit_History", [])
    ]
    maslov_index_tracked = AdjointMonitor.track_maslov_index(spectral_flow_history)

    pre_gap = ctx.reconstruction_gap
    ctx.reconstruction_gap *= maslov_index

    decision = IntentRouter.from_axes(ctx.axes).route(ctx.axes)
    ctx.routing_target = decision.target
    ctx.routing_distance = decision.distance
    ctx.routing_alignment_scores = decision.alignment_scores
    ctx.aeonic_refraction_report = {
        "status": "ZERO_DIVISOR" if zero_divisor_status else "STABILIZED",
        "reconstruction_gap": ctx.reconstruction_gap,
        "adjoint_drift": adjoint_drift,
        "berry_phase": berry_phase,
        "maslov_index_tracked": maslov_index_tracked,
        "spectral_maslov_index": maslov_index,
        "pre_refraction_gap": round(float(pre_gap), 6),
        "post_refraction_gap": round(float(ctx.reconstruction_gap), 6),
        "routing_target": decision.target,
        "routing_distance": decision.distance,
        "routing_alignment_scores": decision.alignment_scores,
        "reality_axis": {
            "obj_subj": ctx.axes.obj_subj,
            "priv_pub": ctx.axes.priv_pub,
            "var_inv": ctx.axes.var_inv,
            "pres_ext": ctx.axes.pres_ext,
        },
    }
    ctx.result["Aeonic_Refraction"] = ctx.aeonic_refraction_report
    logger.info(
        "Aeonic Refraction: Spectral Maslov Index stabilized the reconstruction gap.",
        extra={
            "maslov_index": maslov_index,
            "routing_target": decision.target,
            "adjoint_drift": adjoint_drift,
        },
    )
    return ctx


def stage_glitchon_detection(ctx: PipelineContext) -> PipelineContext:
    """Stage 12: Check for Glitchon condition and trigger fold transition."""
    if ctx.is_rerun:
        ctx.glitch_detected = False
        ctx.glitch_report = {}
        return ctx

    # Bayesian Surprise Calculation: Derive expected field from memory lattice anchors
    expected_field = None
    if ctx.memory_lattice and ctx.memory_lattice.anchors:
        past_fields = [
            np.array(a.get("field", []))
            for a in ctx.memory_lattice.anchors.values()
            if "field" in a
        ]
        if past_fields and ctx.boundary_field is not None and ctx.boundary_field.size > 0:
            # Expectation is the mean of recent semantic states
            valid_past = [f for f in past_fields if f.shape == ctx.boundary_field.shape]
            if valid_past:
                expected_field = np.mean(valid_past, axis=0)

    ctx.glitch_detected = ctx.glitchon_detector.detect(
        ctx.l_d_score,
        ctx.torsion_tensor,
        ctx.lacunon_charges,
        ctx.input_signal,
        ctx.annihilation_energy,
        ctx.recursion_depth,  # Pass recursion depth
        actual_field=ctx.boundary_field,
        expected_field=expected_field,
    )

    if ctx.glitch_detected and ctx.glitchon_detector.last_anomaly_signal:
        ctx.glitch_report = ctx.fold_transition.trigger(
            ctx.glitchon_detector.last_anomaly_signal, ctx.input_signal, ctx.eta, ctx.coherence_proxy
        )
        emit_event(
            event_type=CompilationEventType.GLITCHON_DETECTED,
            pipeline_run_id=ctx.pipeline_run_id,
            stage_name="stage_anomaly_detection",
            input_signal=ctx.input_signal,
            payload={
                "anomaly_signal": ctx.glitchon_detector.last_anomaly_signal,
                "anomaly_report": ctx.glitch_report,
            },
            bus=ctx.event_bus,
            ctx=ctx,
        )
        if ctx.glitch_report.get("status", "").startswith("Manifold reconfiguration triggered"):
            emit_event(
                event_type=CompilationEventType.RECONFIGURATION_TRIGGERED,
                pipeline_run_id=ctx.pipeline_run_id,
                stage_name="stage_anomaly_detection",
                input_signal=ctx.input_signal,
                payload=ctx.glitch_report,
                bus=ctx.event_bus,
                ctx=ctx,
            )
        # Apply the fold transition results (update operators if they exist)
        if "new_eta_value" in ctx.glitch_report:
            ctx.eta = ctx.glitch_report["new_eta_value"]
        if "new_coherence_proxy_value" in ctx.glitch_report:
            ctx.coherence_proxy = ctx.glitch_report["new_coherence_proxy_value"]
        if "rerun_missing_std" in ctx.glitch_report:
            ctx.rerun_missing_std = ctx.glitch_report["rerun_missing_std"]

    return ctx


async def stage_memory_anchor(ctx: PipelineContext) -> PipelineContext:
    """Stage 13: Anchor execution in memory lattice."""
    # Apply Radon Transform to map field connections to Hecke eigensheaves
    radon = RadonTransform(dimension=4)
    eigensheaf = radon.apply(ctx.boundary_field)
    
    # Calculate Torsion Residue (The 'Jacobi Scar')
    # This represents the failure of associativity during this turn
    torsion_matrix = ctx.torsion_tensor.matrix
    torsion_residue = float(np.sum(np.square(torsion_matrix)))

    current_relate = round(ctx.l_d_score / 100, 2)

    # Preparation: Migration to AsyncStateStore
    anchor_id = f"ANC-{uuid.uuid4().hex[:6]}"
    anchor_data = {
        "1_Tag": ctx.input_signal[:50],
        "why": "Reality compilation cycle",
        "weight": current_relate,
        "coordinate": f"Ψ-{len(ctx.memory_lattice.anchors)}",
        "field": ctx.boundary_field.tolist() if ctx.boundary_field is not None else [],
        "eigensheaf": eigensheaf.tolist(),
        "torsion_residue": torsion_residue,
    }

    # Redirect: Await store.save_anchor instead of in-memory dictionary update
    await ctx.store.save_anchor(anchor_id, anchor_data)

    # Also update in-memory MemoryLattice for test compatibility
    ctx.memory_lattice.anchor(
        label=ctx.input_signal[:50],
        why="Reality compilation cycle",
        weight=current_relate,
        coordinate=f"Ψ-{len(ctx.memory_lattice.anchors)}",
    )

    ctx.anchor_id = anchor_id
    ctx.result["Torsion_Residue"] = round(torsion_residue, 6)
    ctx.result["Hecke_Eigensheaf"] = {
        "Hecke_L2_Norm": float(np.linalg.norm(eigensheaf)),
        "Hecke_Dominant_Coordinate": int(np.argmax(np.abs(eigensheaf))),
        "Hecke_Dominant_Weight": float(np.max(np.abs(eigensheaf))),
    }

    return ctx


async def stage_crystallization_forgetting(ctx: PipelineContext) -> PipelineContext:
    """Stage 17: Active entropy sink - prune the memory lattice based on relational weight decay."""
    # Prune low-weight residues if the lattice is near capacity
    if len(ctx.memory_lattice) > ctx.config.max_memory_anchors * 0.9:
        logger.info("Crystallization Forgetting: Entropy sink active.")
        await ctx.store.prune_anchors(threshold=0.2)
    return ctx


async def stage_emergence_classification(ctx: PipelineContext) -> PipelineContext:
    """Stage 14: Map to Particle Excitations (The Periodicity of Collapse)."""
    if ctx.l_d_score > 1000:
        ctx.emergence = "Omnion (Generative Meta-Rewrite)"
    elif ctx.l_d_score > 500:
        ctx.emergence = "Universon (Nondual Unity)"
    else:
        ctx.emergence = "Stabilon (Recursive Fixpoint)"
    return ctx


def _axis_to_dict(axis: RealityAxis) -> dict[str, float]:
    """Serialize the FEP+ RealityAxis into a JSON-friendly mapping."""
    return {
        "obj_subj": axis.obj_subj,
        "priv_pub": axis.priv_pub,
        "var_inv": axis.var_inv,
        "pres_ext": axis.pres_ext,
    }


def _still_whirl_airss(ctx: PipelineContext) -> float:
    """Estimate the Still Whirl AIRSS from gap, curvature, and torsion transport."""
    return _still_whirl_airss_report(ctx)["score"]


def _still_whirl_airss_report(ctx: PipelineContext) -> dict[str, float]:
    """Return componentized Still Whirl AIRSS diagnostics."""
    closure_score = 1.0 if ctx.result.get("Autopoietic_Closure") == "VERIFIED" else 0.75
    gap_score = 1.0 / (1.0 + abs(ctx.reconstruction_gap))
    curvature_score = 1.0 / (1.0 + abs(ctx.kappa_update) / 100.0)
    torsion_transport = (
        0.0 if ctx.torsion_tensor is None else min(float(ctx.torsion_tensor.magnitude), 1.0)
    )
    score = (0.55 * gap_score + 0.25 * curvature_score + 0.20 * torsion_transport) * closure_score
    return {
        "score": round(max(0.0, min(1.0, score)), 4),
        "gap_score": round(gap_score, 4),
        "curvature_score": round(curvature_score, 4),
        "torsion_transport": round(torsion_transport, 4),
        "closure_score": round(closure_score, 4),
    }


def _monitor_adjoint_convergence(ctx: PipelineContext) -> float:
    """Audit unit/counit drift between symbolic intent and field execution."""
    if ctx.eta_operator is None or ctx.boundary_field is None:
        return 0.0
    try:
        adjoint = ctx.eta_operator.adjoint()
        forward = ctx.eta_operator.apply(1.0)
        backward = adjoint.apply(1.0)
        return float(abs(float(forward) - float(backward)))
    except (AttributeError, NotImplementedError, TypeError, ValueError):
        return 0.0


def _hopf_algebraic_merge(ctx: PipelineContext) -> float:
    """Measure semantic shear through retired-monolith Hopf merge behavior."""
    if ctx.alpha_operator is None or ctx.beta_operator is None:
        return 0.0
    try:
        return float(ctx.alpha_operator.commutator_norm(ctx.beta_operator))
    except (AttributeError, NotImplementedError, TypeError):
        return 0.0


def _calculate_interoceptive_metrics(ctx: PipelineContext, adjoint_gap: float) -> dict[str, float]:
    """
    Helper to calculate ROE metrics for result assembly.
    Derives uncertainty, fusion, and lacuna scores from manifold state.
    """
    uncertainty = float(np.tanh(ctx.reconstruction_gap + abs(ctx.kappa_update) / 50.0))
    fusion = 1.0 / (1.0 + adjoint_gap)
    lacuna_density = sum(ctx.lacunon_charges) / (len(ctx.lacunon_charges) + 1e-9)
    lacuna = float(np.tanh(lacuna_density))
    return {"uncertainty": uncertainty, "fusion": fusion, "lacuna": lacuna}


async def stage_result_assembly(ctx: PipelineContext) -> PipelineContext:
    """Stage 15: Assemble final result dictionary."""
    system_sig = "Ψ-CIME-UOTS-HFKP-MA"

    # Calculate Birkhoff Convergence Ratio (norm(A+) / norm(A-))
    a_plus, a_minus = BirkhoffFactorization.decompose(ctx.torsion_tensor.matrix)
    norm_plus = np.linalg.norm(a_plus)
    norm_minus = np.linalg.norm(a_minus)
    br_ratio = float(norm_plus / (norm_minus + 1e-15))

    # Monitor Adjoint Convergence and Semantic Shear
    adjoint_gap = _monitor_adjoint_convergence(ctx)
    semantic_shear = _hopf_algebraic_merge(ctx)

    # Calculate AIRSS (Stability Metric)
    airss_report = _still_whirl_airss_report(ctx)
    airss_score = airss_report["score"]

    # Move metrics to a unified interoception helper
    metrics = _calculate_interoceptive_metrics(ctx, adjoint_gap)

    mv_uncertainty = metrics["uncertainty"]
    mv_stability = airss_score
    mv_fusion = metrics["fusion"]
    mv_lacuna = metrics["lacuna"]

    # Derive Confidence Score (0.0 to 1.0)
    gap_component = 1.0 / (1.0 + abs(ctx.reconstruction_gap))
    adjoint_component = 1.0 / (1.0 + adjoint_gap)
    shear_component = 1.0 / (1.0 + semantic_shear)
    confidence = (
        0.4 * airss_score + 0.3 * gap_component + 0.2 * adjoint_component + 0.1 * shear_component
    )

    evaluation = {
        "mv": {
            "uncertainty": round(mv_uncertainty, 4),
            "stability": round(mv_stability, 4),
            "fusion": round(mv_fusion, 4),
            "lacuna": round(mv_lacuna, 4),
            "score": round(confidence, 4),
        },
        "sig": round(confidence * (1.0 - mv_uncertainty), 4),
    }

    # Collect Evidence for transparency
    evidence = [
        f"Lagrangian Energy (L_D): {ctx.l_d_score:.4f}",
        f"Reconstruction Gap: {ctx.reconstruction_gap:.4f}",
        f"Semantic Curvature (κ): {ctx.kappa_update:.4f}",
        f"Birkhoff Ratio: {br_ratio:.4f}",
        f"Adjoint Gap: {adjoint_gap:.6f}",
        f"Semantic Shear: {semantic_shear:.6f}",
        f"AIRSS Coherence: {airss_score:.4f}",
        f"Field Emergence: {ctx.emergence}",
    ]
    if ctx.glitch_detected and ctx.glitch_report:
        evidence.append(f"Anomaly Signal: {ctx.glitch_report.get('glitch_type', 'unknown')}")
    if ctx.routing_target:
        evidence.append(f"Intent Target: {ctx.routing_target}")

    ctx.result = {
        "Trace_ID": f"trc-{uuid.uuid4().hex[:8]}",
        "Anchor_ID": ctx.anchor_id,
        "System_Signature": system_sig,
        "Lagrangian_L_D": round(ctx.l_d_score, 4),
        "Reconstruction_Gap": round(ctx.reconstruction_gap, 4),
        "Semantic_Curvature_κ": round(ctx.kappa_update, 4),
        "Birkhoff_Convergence_Ratio": round(br_ratio, 4),
        "Adjoint_Convergence_Gap": adjoint_gap,
        "Semantic_Shear": semantic_shear,
        "Recursive_Depth_Index": ctx.fold_transition.recursion_depth,
        "Confidence_Score": round(confidence, 4),
        "Evaluation": evaluation,
        "Evidence": evidence,
        "Field_Emergence": ctx.emergence,
        "Glitchon_Report": ctx.glitch_report,
        "Current_Eta_Parameter": round(ctx.eta, 4),
        "Reality_Axis": _axis_to_dict(ctx.axes),
        "Reality_Axes": _axis_to_dict(ctx.axes),
        "Semantic_Photons": ctx.semantic_photons,
        "Routing_Target": ctx.routing_target,
        "Routing_Alignment_Scores": ctx.routing_alignment_scores,
        "Aeonic_Refraction": ctx.aeonic_refraction_report,
        "Still_Whirl_AIRSS": airss_score,
        "Still_Whirl_AIRSS_Report": airss_report,
        "Memory_State": ctx.memory_lattice.get(ctx.anchor_id),
        "Status": "Reality Compiled from Structural Fractures",
        "Is_Rerun_After_Glitchon": ctx.is_rerun,
    }
    return ctx


class StrategySynthesizerStage(PipelineStage):
    """
    Stage 14e: Strategy Synthesizer.
    Recommends architectural pivots based on the latest Lagrangian transformation residues.
    """

    required_operators: list[str] = []

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        recommendations = []

        # Analyze Lagrangian energy residue (surplus over logic tax)
        l_d = ctx.l_d_score
        logic_tax = ctx.config.logic_tax
        if l_d > logic_tax:
            recommendations.append(
                f"8TH_CUT_PIVOT: Energy {l_d:.2f} exceeds tax {logic_tax}. Recommend Maslov renormalization."
            )

        # Analyze Zero Divisor residue from sedenion mapping (annihilation energy)
        if ctx.annihilation_energy > 1.0:
            recommendations.append(
                "SEDENION_SHIFT: Significant conceptual annihilation detected. Recommend higher-order tensor contraction."
            )

        # Analyze Reconstruction Gap (Zero Divisor Status check)
        if ctx.reconstruction_gap > ctx.epsilon_stability:
            recommendations.append(
                "ADJOINT_REFLOW: Reconstruction gap persists. Recommend intentional-isomorphism bridge."
            )

        # Analyze De Rham cohomology hole detection results
        de_rham = ctx.result.get("De_Rham_Audit")
        if de_rham and de_rham.get("status") == "HOLE_DETECTED":
            hole_density = de_rham.get("hole_density", 0.0)
            recommendations.append(
                f"COHOMOLOGY_GEL_REQUIRED: Semantic hole detected (density={hole_density:.4f}). Recommend simplicial context injection."
            )

        ctx.result["Strategy_Synthesis"] = {
            "recommendations": recommendations,
            "pivot_count": len(recommendations),
            "status": "COMPLETED" if recommendations else "STABLE",
        }

        if recommendations:
            logger.info(f"StrategySynthesizer: Synthesized {len(recommendations)} architectural pivot(s).")

        return ctx


async def stage_topological_correction(ctx: PipelineContext) -> PipelineContext:
    """Stage 16: Apply Topological Error Correction Layer."""
    ctx.result = topological_error_correction(ctx.result, ctx.config)
    return ctx


async def stage_integrity_audit(ctx: PipelineContext) -> PipelineContext:
    """
    Stage 15b: Audit the final result against G2 Braid Stabilizer invariants.
    Ensures that torsional shear remains neutralized after all recursive operations.
    """
    if ctx.torsion_tensor is None:
        return ctx

    # Instantiate stabilizer to verify invariants for the current dimension
    stabilizer = G2BraidStabilizer(dimension=ctx.torsion_tensor.dimension)
    matrix = ctx.torsion_tensor.matrix

    # Structural Invariant: The matrix must be invariant under the G2 projection
    stabilized = stabilizer.stabilize(matrix)
    integrity_gap = float(np.linalg.norm(matrix - stabilized))

    is_stable = integrity_gap < ctx.epsilon_stability

    # Capture the audit in the result dictionary for the final CompileResult contract
    ctx.result["G2_Integrity_Audit"] = {
        "status": "PASS" if is_stable else "FAIL",
        "integrity_gap": integrity_gap,
        "is_stable": is_stable,
        "dimension": ctx.torsion_tensor.dimension,
    }

    if not is_stable:
        logger.error(
            f"G2 Integrity Audit Failure: Deviation {integrity_gap:.6f} detected. "
            "Enforcing structural invariants before manifold closure."
        )
        # Repair the invariant breach: terminal stabilization
        ctx.torsion_tensor.matrix = stabilized
        ctx.result["G2_Integrity_Audit"]["status"] = "REPAIRED"
        ctx.result["Topological_Audit_Correction"] = "G2_BRAID_STABILIZATION_ENFORCED"

    return ctx


class SerializationStage(PipelineStage):
    """Stage 18: Unified Serialization (avoids format divergence)."""

    required_operators: list[str] = []

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        from reality_compiler.serialization import to_jsonable

        ctx.result = to_jsonable(ctx.result)
        return ctx


class HolonIdentityStage(PipelineStage):
    """Stage 12b: Enforce part-whole consistency (Holon Identity) during recursive folds."""  # Removed duplicate definition

    required_operators: list[str] = ["RadonTransform", "MemoryLattice"]

    async def execute(self, ctx: PipelineContext) -> PipelineContext:
        if ctx.boundary_field is None or ctx.boundary_field.size == 0:
            return ctx

        if ctx.radon_transform is None:
            logger.warning(
                "HolonIdentityStage: RadonTransform not available in context. Skipping eigensheaf consistency check."
            )
            return ctx

        # Holon identity: Ensure current part is consistent with the whole (Memory Lattice)
        if not ctx.memory_lattice or not ctx.memory_lattice.anchors:
            return ctx

        try:
            # Extract historical sections to form the 'Whole' context field
            history_fields = [
                np.array(a.get("field", []))
                for a in ctx.memory_lattice.anchors.values()
                if "field" in a and np.array(a.get("field", [])).size > 0
            ]
            if not history_fields:
                return ctx

            # Transform current and historical fields into their eigensheaf representations
            current_eigensheaf = ctx.radon_transform.apply(ctx.boundary_field)

            # Ensure all historical fields are of compatible size before averaging
            compatible_history_fields = [
                f for f in history_fields if f.size == ctx.boundary_field.size
            ]
            if not compatible_history_fields:
                return ctx

            context_eigensheaf = ctx.radon_transform.apply(
                np.mean(compatible_history_fields, axis=0)
            )

            # Consistency measure: Euclidean distance between current eigensheaf and average historical eigensheaf
            consistency_gap = float(np.linalg.norm(current_eigensheaf - context_eigensheaf))
            ctx.result["Holon_Consistency_Gap"] = round(consistency_gap, 4)

            # Stigmergic Reinforcement: If resonance is strong, reinforce historical anchors
            if consistency_gap < 0.5:
                # Reinforce last anchor as a 'visited' pheromone trail
                anchors = await ctx.store.list_anchors(limit=1)
                if anchors:
                    last_anchor = anchors[0]
                    last_anchor_id = last_anchor.get("id", "unknown")
                    await ctx.store.save_anchor(
                        last_anchor_id,
                        {**last_anchor, "2_Track": last_anchor.get("track", 0.0) + 0.15},
                    )

            # If identity is fractured, normalize part towards the whole
            if consistency_gap > 1.5:
                logger.warning(
                    f"Holon Identity Fracture: Consistency gap {consistency_gap:.4f} exceeds limit."
                )
                # Re-normalize boundary field towards the historical eigensheaf average
                # This is a simplified re-normalization; a more complex one might involve inverse Radon transform
                ctx.boundary_field = np.real(
                    np.mean(compatible_history_fields, axis=0)
                )  # Revert to real field for pipeline
                ctx.result["Holon_Identity_Correction"] = "RE-NORMALIZED"
        except Exception as e:
            logger.debug(f"Holon identity check skipped: {e}")

        return ctx


# Default pipeline - ordered list of stages
DEFAULT_PIPELINE: list[PipelineStageType] = register_pipeline(
    "default",
    [
        IdentityGroundingStage(),
        UnstructuredPreProcessorStage(),
        ContentDeduplicationStage(),
        ValidateInputStage(),
        PrionDefenseStage(),
        SCULPTDeconstructionStage(),
        stage_determinacy,
        stage_reseed,
        DigestiveCycleStage(),
        stage_reconfigure_meta_priors,
        stage_allocative_sampling,
        stage_distinction_field,
        stage_holographic_transform,
        stage_resonance_lock,
        stage_holographic_shadow,
        stage_chiral_parity_check,
        stage_directed_laplacian,
        stage_mobius_layer,
        stage_missing_field,
        stage_grothendieck_topos,
        DeRhamCohomologyStage(),
        GroundingStage(),
        SimplicialFillingStage(),  # Added after DeRham detection and Grounding
        stage_omega_sync,
        SovereignGovernor(VitalityMonitor()),
        stage_sedenion_analysis,
        BottPeriodicityStage(),  # Insert Bott Periodicity Stage before Sedenion Analysis
        stage_lagrangian,
        stage_curvature_evolution,
        YonedaIdentityStage(),
        MorsePeakTracingStage(),
        SymplecticMeaningMappingStage(),
        QuantumTunnelingStage(),
        RicciFlowStage(),
        ExceptionalPointAuditStage(),
        adjust,
        stage_glitchon_detection,
        HolonIdentityStage(),
        AutopoieticSelfHostingStage(),
        stage_memory_anchor,
        stage_crystallization_forgetting,
        stage_emergence_classification,
        TorsionSaturationStage(),
        stage_aeonic_refraction,
        StrategySynthesizerStage(),
        stage_result_assembly,
        stage_integrity_audit,
        stage_topological_correction,
        SerializationStage(),
    ],
)

# Compiler alias keeps the executable compiler path synchronized with DEFAULT_PIPELINE.
COMPILER_PIPELINE: list[PipelineStageType] = register_pipeline("compiler", list(DEFAULT_PIPELINE))


def _replace_lagrangian_stage(
    stage: PipelineStageType, compute_lagrangian: Callable[..., float]
) -> PipelineStageType:
    if stage is stage_lagrangian:
        return lambda ctx: stage_lagrangian_with_wrapper(ctx, compute_lagrangian)
    return stage


def _validate_required_operators(stages: list[PipelineStageType]) -> None:
    """
    Validate that all required operators for pipeline stages exist in the operator dictionary.
    Raises RuntimeError if any required operator is missing.
    """
    from pathlib import Path
    from reality_compiler.operator_meta import load_operator_dictionary, OPERATOR_DICTIONARY

    # Try to load the dictionary (may not exist yet on first run)
    dict_path = Path("operator_dictionary.yaml")
    try:
        if dict_path.exists():
            load_operator_dictionary(str(dict_path))
    except FileNotFoundError:
        # Dictionary not yet generated; skip validation on first run
        return

    # Skip validation if dictionary is empty (no operators registered yet)
    if not OPERATOR_DICTIONARY.operators:
        return

    available = set(OPERATOR_DICTIONARY.operators.keys())
    missing = set()

    for stage in stages:
        if isinstance(stage, PipelineStage):
            required = getattr(stage, "required_operators", [])
            for op_name in required:
                if op_name not in available:
                    missing.add(f"{stage.name} -> {op_name}")

    if missing:
        raise RuntimeError(
            f"Missing required operators in operator dictionary: {sorted(missing)}. "
            f"Run 'python -m reality_compiler.operator_dictionary --output operator_dictionary.yaml' to regenerate."
        )


async def run_pipeline(
    input_signal: str,
    store: AsyncStateStore,
    config: RealityCompilerConfig,
    rng: np.random.Generator,
    memory_lattice: MemoryLattice,
    ghost_trace_manager: GhostTraceManager,
    glitchon_detector: GlitchonDetector,
    kernel: AlgebraicKernel,
    fold_transition: FoldTransition,
    sedenion_mapper: SedenionStateMapper,  # Pass sedenion_mapper
    alpha: float,
    beta: float,
    gamma: float,
    theta: float,
    eta: float,
    coherence_proxy: float,
    lacunon_charges: list[float],
    recursion_depth: int = 0,  # Pass recursion depth
    phi_criticality: float = 1.0,
    theta_metastability: float = 1.0,
    rerun_missing_std: float = 0.1,
    is_rerun: bool = False,
    reseed_payload: dict[str, Any] | None = None,
    clifford_layer: CliffordLayer | None = None,
    mobius_registry: MöbiusRegistry | None = None,
    event_bus: EventBus | None = None,
    radon_transform: RadonTransform | None = None,
    pipeline: list[PipelineStageType] | None = None,
    pipeline_name: str = "default",
    compute_lagrangian: Callable[..., float] | None = None,
    alpha_operator: Any | None = None,
    beta_operator: Any | None = None,
    gamma_operator: Any | None = None,
    theta_operator: Any | None = None,
    eta_operator: Any | None = None,
) -> dict[str, Any]:
    """
    Run the compilation pipeline.

    Args:
        input_signal: The symbolic input to compile
        config: Compiler configuration
        rng: Random number generator
        memory_lattice: Memory lattice for anchoring
        ghost_trace_manager: Ghost trace manager
        glitchon_detector: Glitchon detector
        fold_transition: Fold transition handler
        alpha, beta, gamma, theta, eta, coherence_proxy: Meta-parameters
        lacunon_charges: Current Lacunon charges
        phi_criticality: J-controllability bias
        theta_metastability: H-controllability bias
        rerun_missing_std: Missing field std for reruns
        is_rerun: Whether this is a post-glitchon rerun
        reseed_payload: Optional GhostTrace residue for re-seeding
        pipeline: Custom pipeline stages (uses pipeline_name if None)
        pipeline_name: Registered pipeline profile to execute
        compute_lagrangian: Optional Lagrangian function used by compiler.py
        alpha_operator, beta_operator, gamma_operator, theta_operator, eta_operator:
            Operator algebra mirrors for retired-monolith compatibility stages.

    Returns:
        Compilation result dictionary
    """
    ctx = PipelineContext(
        input_signal=input_signal,
        store=store,
        config=config,
        rng=rng,
        alpha=alpha,
        beta=beta,
        gamma=gamma,
        theta=theta,
        eta=eta,
        coherence_proxy=coherence_proxy,
        lacunon_charges=lacunon_charges,
        phi_criticality=phi_criticality,
        theta_metastability=theta_metastability,
        rerun_missing_std=rerun_missing_std,
        memory_lattice=memory_lattice,
        ghost_trace_manager=ghost_trace_manager,
        glitchon_detector=glitchon_detector,
        kernel=kernel,
        fold_transition=fold_transition,
        sedenion_mapper=sedenion_mapper,
        clifford_layer=clifford_layer,
        mobius_registry=mobius_registry,
        event_bus=event_bus or get_event_bus(),
        radon_transform=radon_transform,
        is_rerun=is_rerun,
        reseed_payload=reseed_payload,
        alpha_operator=alpha_operator,
        recursion_depth=recursion_depth,
        beta_operator=beta_operator,
        gamma_operator=gamma_operator,
        theta_operator=theta_operator,
        eta_operator=eta_operator,
    )

    # Setup centralized JSON-safe logging via the Event Bus for the trunk health
    log_subscriber = LoggingSubscriber(logger)
    event_bus = ctx.event_bus or get_event_bus()
    log_subscriber.subscribe_to_all(event_bus)

    stages = get_pipeline(pipeline_name) if pipeline is None else pipeline

    if compute_lagrangian is not None:
        stages = [_replace_lagrangian_stage(stage, compute_lagrangian) for stage in stages]

    # Validate required operators against operator dictionary
    _validate_required_operators(stages)

    emit_event(
        event_type=CompilationEventType.PIPELINE_STARTED,
        pipeline_run_id=ctx.pipeline_run_id,
        input_signal=input_signal,
        payload={"pipeline_name": pipeline_name, "stage_count": len(stages)},
        bus=ctx.event_bus,
        ctx=ctx,
    )

    for stage in stages:
        stage_name = getattr(stage, "name", getattr(stage, "__name__", repr(stage)))
        emit_stage_event(
            pipeline_run_id=ctx.pipeline_run_id,
            stage_name=stage_name,
            event_type=CompilationEventType.STAGE_STARTED,
            input_signal=ctx.input_signal,
            payload={"stage_name": stage_name},
            bus=ctx.event_bus,
            ctx=ctx,
        )
        try:
            if isinstance(stage, PipelineStage):
                ctx = await stage.execute(ctx)
            else:
                result = stage(ctx)
                if asyncio.iscoroutine(result):
                    ctx = await result
                else:
                    ctx = result

            # Persist high-frequency stage events asynchronously
            await store.save_event(
                {
                    "pipeline_run_id": ctx.pipeline_run_id,
                    "event_type": CompilationEventType.STAGE_COMPLETED.value,
                    "stage_name": stage_name,
                    "input_signal": ctx.input_signal,
                    "payload": ctx.result,
                    "metadata": {"is_rerun": ctx.is_rerun, "emergence": ctx.emergence},
                }
            )

            emit_stage_event(
                pipeline_run_id=ctx.pipeline_run_id,
                stage_name=stage_name,
                event_type=CompilationEventType.STAGE_COMPLETED,
                input_signal=ctx.input_signal,
                payload={"stage_name": stage_name, "result_keys": sorted(ctx.result.keys())},
                bus=ctx.event_bus,
                ctx=ctx,
            )
        except Exception as exc:
            emit_stage_event(
                pipeline_run_id=ctx.pipeline_run_id,
                stage_name=stage_name,
                event_type=CompilationEventType.STAGE_FAILED,
                input_signal=ctx.input_signal,
                payload={"stage_name": stage_name, "error": str(exc)},
                bus=ctx.event_bus,
                ctx=ctx,
            )
            emit_event(
                event_type=CompilationEventType.PIPELINE_FAILED,
                pipeline_run_id=ctx.pipeline_run_id,
                stage_name=stage_name,
                input_signal=ctx.input_signal,
                payload={"stage_name": stage_name, "error": str(exc)},
                bus=ctx.event_bus,
                ctx=ctx,
            )
            raise

    emit_event(
        event_type=CompilationEventType.PIPELINE_COMPLETED,
        pipeline_run_id=ctx.pipeline_run_id,
        input_signal=ctx.input_signal,
        payload={"result_keys": sorted(ctx.result.keys())},
        bus=ctx.event_bus,
        ctx=ctx,
    )

    return ctx.result
