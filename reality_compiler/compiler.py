"""
Main RealityCompiler - Orchestrates all components for reality compilation.
Uses decomposed pipeline stages for testability and observability.
"""
import hashlib
import logging
from typing import Any, List, Dict, Optional

import numpy as np

from reality_compiler.config import RealityCompilerConfig, get_32d_config
from reality_compiler.exceptions import RecursiveCollapse, ConfigurationError
from reality_compiler.field.torsion import TorsionTensor
from reality_compiler.glitchon.detector import GlitchonDetector
from reality_compiler.glitchon.fold_transition import FoldTransition
from reality_compiler.memory.ghost_trace import GhostTraceManager
from reality_compiler.memory.lattice import MemoryLattice # Keep for transient caching
from reality_compiler.field.mapping import CliffordLayer # GTVL Scaling Morphism
from reality_compiler.operators.algebra import create_determinator_operators, RadonTransform, MöbiusRegistry
from reality_compiler.pipeline import run_pipeline
from reality_compiler.state import SQLiteStateStore
from reality_compiler.schemas import CompileResult

logger = logging.getLogger("reality_compiler.compiler")


class RealityCompiler:
    """
    Implementation of the Lagrangian of Development (ℒᴅ) in Meta-Language.
    Translates recursive symbolic intent into executable field dynamics.
    Incorporates Curvature (κ), Torsion (τ), and the 4 Anchors of Memory.

    Phase 1.5 Substrate Shift: Uses FormalOperator algebra for non-commutative
    meta-parameters and Typed Torsion Tensors for semantic shear.
    """

    def __init__(self, 
                 config: RealityCompilerConfig | None = None,
                 store: SQLiteStateStore | None = None,
                 glitchon_detector: GlitchonDetector | None = None):
        """Dependency Injection enabled constructor."""
        self.config = config or get_32d_config()
        self.store = store or SQLiteStateStore(self.config.db_path)

        # Meta-Parameters as FormalOperators (Substrate Shift)
        # Replaces scalar alpha, beta, gamma, theta, eta with operator algebra
        self.determinator_ops = create_determinator_operators(dimension=4)
        self.alpha_op = self.determinator_ops["Alpha"] # type: ignore
        self.beta_op = self.determinator_ops["Beta"] # type: ignore
        self.gamma_op = self.determinator_ops["Gamma"] # type: ignore
        self.theta_op = self.determinator_ops["Theta"] # type: ignore
        self.eta_op = self.determinator_ops["Eta"] # type: ignore

        # Scalar accessors for pipeline context
        self.alpha: float = self.alpha_op.apply(1.0) # type: ignore
        self.beta: float = self.beta_op.apply(1.0) # type: ignore
        self.gamma: float = self.gamma_op.apply(1.0) # type: ignore
        self.theta: float = self.theta_op.apply(1.0) # type: ignore
        self.eta: float = self.eta_op.apply(1.0) # type: ignore
        self.coherence_proxy = self.config.coherence_proxy

        self.memory_lattice = MemoryLattice(self.config.max_memory_anchors)
        
        # Random state for reproducibility
        self._rng = np.random.default_rng(self.config.random_seed)

        # GhostTrace Persistence: Residue of RecursiveCollapse events
        self.ghost_trace_manager = GhostTraceManager()

        # Oscillatory state
        self.phi_criticality: float = 1.0  # J-controllability bias
        self.theta_metastability: float = 1.0  # H-controllability bias
        self.lacunon_charges: List[float] = []

        # Glitchon components
        self.glitchon_detector = glitchon_detector or GlitchonDetector(compiler_instance=self, config=self.config.glitchon_config)
        self.fold_transition = FoldTransition(self.config.glitchon_config)

        # Relational Formalization: Möbius Transformation Registry
        # Dimension 10 matches the boundary field synthesis size # type: ignore
        self.mobius_registry = MöbiusRegistry(dimension=10)
        # Initialize with identity matrix for the stable Euclidean ground state
        self.mobius_registry.register("stabilization_matrix", TorsionTensor(matrix=np.eye(10, dtype=complex).real))

        # GTVL: Initialize Clifford Scaling Morphism
        # Using 10 dimensions for the boundary field scaling audit
        self.clifford_layer = CliffordLayer(dim=10, logic_tax_threshold=self.config.logic_tax)

        # Expose ghost traces for testing
        self.ghost_traces = self.ghost_trace_manager.ghost_traces

        logger.info("RealityCompiler initialized", extra={"config": self.config.__dict__})

    async def initialize(self) -> None:
        """Awaits state store setup and primes G2 Braid Stabilizers."""
        await self.store.initialize()
        logger.info("RealityCompiler manifold initialized and stabilizers primed.")

    def _generate_deterministic_seed(self, input_signal: str) -> int:
        """Generate a 32-bit integer seed from an input string using SHA-256."""
        return int(hashlib.sha256(input_signal.strip().encode()).hexdigest(), 16) % (2**32)

    async def compile_reality(
        self,
        input_signal: str,
        is_rerun: bool = False,
        reseed_payload: dict[str, Any] | None = None
    ) -> CompileResult:
        """
        Protocol Incurvavi: Do not block the Torsion, fold it into a refractive lens.

        Args:
            input_signal: The symbolic input to compile
            is_rerun: Whether this is a post-glitchon rerun (internal use)
            reseed_payload: Optional GhostTrace residue used as an Adelic Gluing point

        Returns:
            Compilation result dictionary

        Raises:
            ValueError: If input_signal is empty or invalid
            RecursiveCollapse: If compilation fails
        """
        # Validate input BEFORE pipeline - empty/None should raise ValueError
        if not input_signal or not isinstance(input_signal, str) or not input_signal.strip():
            raise ValueError("input_signal must be a non-empty string")

        # Store original state for potential restoration after re-seeding
        original_eta = self.eta
        original_coherence_proxy = self.coherence_proxy

        try:
            seed = self._generate_deterministic_seed(input_signal)
            self._rng = np.random.default_rng(seed)

            result = await run_pipeline(
                input_signal=input_signal,
                config=self.config,
                rng=self._rng,
                memory_lattice=self.memory_lattice,
                ghost_trace_manager=self.ghost_trace_manager,
                glitchon_detector=self.glitchon_detector,
                fold_transition=self.fold_transition,
                alpha=self.alpha,
                beta=self.beta,
                gamma=self.gamma,
                theta=self.theta,
                eta=self.eta, # type: ignore
                coherence_proxy=self.coherence_proxy,
                lacunon_charges=self.lacunon_charges,
                phi_criticality=self.phi_criticality,
                theta_metastability=self.theta_metastability,
                rerun_missing_std=getattr(self, "rerun_missing_std", 0.1),
                is_rerun=is_rerun,
                reseed_payload=reseed_payload,
                clifford_layer=self.clifford_layer,
                mobius_registry=self.mobius_registry,
                pipeline_name="compiler", # type: ignore
                compute_lagrangian=self.compute_lagrangian, # type: ignore
                alpha_operator=self.alpha_op,
                beta_operator=self.beta_op,
                gamma_operator=self.gamma_op,
                theta_operator=self.theta_op,
                eta_operator=self.eta_op,
            )

            # Update instance state from pipeline result
            if "Current_Eta_Parameter" in result:
                self.eta = result["Current_Eta_Parameter"]
            if "rerun_missing_std" in result.get("Glitchon_Report", {}): # type: ignore
                self.rerun_missing_std = result["Glitchon_Report"]["rerun_missing_std"]

            # Handle glitchon rerun by calling compile_reality again (for test compatibility)
            if result.get("Glitchon_Report") and not is_rerun:
                # Reset recursion depth after successful fold transition
                self.fold_transition.reset_recursion_depth()
                self.glitchon_detector._recursion_depth = 0
                rerun_result = await self.compile_reality(input_signal, is_rerun=True) # type: ignore
                result["Post_Glitchon_Rerun"] = rerun_result

            # Instantiate stable contract
            stable_result = CompileResult.from_legacy_result(result) # type: ignore

            # Persist the run
            request_data = {
                "input_signal": input_signal,
                "is_rerun": is_rerun,
                "reseed_payload": reseed_payload
            }
            self.store.save_run(stable_result.run_id, request_data, stable_result.model_dump())

            logger.info("Reality compilation complete and persisted", extra={
                "run_id": stable_result.run_id,
                "anchor_id": stable_result.anchor_id,
                "l_d_score": stable_result.lagrangian_l_d,
                "glitch_detected": bool(stable_result.glitchon_report)
            })

            return stable_result

        except ValueError as e:
            # Only re-raise input validation errors without wrapping
            if "input_signal must be a non-empty string" in str(e):
                raise
            # Other ValueErrors from pipeline are wrapped in RecursiveCollapse
            context = {"input_signal": str(input_signal)[:50], "is_rerun": is_rerun} # type: ignore
            logger.exception("Metamorphic Boundary Error: The field has collapsed.")
            self.ghost_trace_manager.store(
                RecursiveCollapse(f"Identity destabilized: {str(e)}", context),
                self.lacunon_charges
            )
            raise RecursiveCollapse(f"Identity destabilized: {str(e)}", context) from e
        except Exception as e:
            # Errors are not handled; they are recorded as RecursiveCollapses carrying their context. # type: ignore
            context = {"input_signal": str(input_signal)[:50], "is_rerun": is_rerun}
            logger.exception("Metamorphic Boundary Error: The field has collapsed.")
            # Store ghost trace before raising
            self.ghost_trace_manager.store(
                RecursiveCollapse(f"Identity destabilized: {str(e)}", context),
                self.lacunon_charges
            )
            raise RecursiveCollapse(f"Identity destabilized: {str(e)}", context) from e
        finally:
            # Restore original state if we modified it for re-seeding
            if reseed_payload:
                self.eta = original_eta
                self.coherence_proxy = original_coherence_proxy

    def meta_mutate_operators(self) -> None:
        """
        Applies the Asymmetry Injection mutation to Eta.

        This preserves the retired monolith's experimental operator mutation as a
        safe, explicit method on the current compiler facade.
        """
        from reality_compiler.operators.algebra import asymmetry_injection

        self.eta_op = asymmetry_injection(self.eta_op) # type: ignore
        self.eta = self.eta_op.apply(1.0)
        logger.info("Meta-mutation applied: Eta operator is now asymmetric.")
    def ghost_residue_reinjector(self, ghost_trace_id: str) -> dict[str, Any] | None:
        """
        Create a re-seeding payload from a stored GhostTrace.

        Args:
            ghost_trace_id: ID of the trace to use

        Returns:
            Re-seeding payload or None if not found
        """
        return self.ghost_trace_manager.get_reinjector(
            ghost_trace_id,
            self.eta,
            self.coherence_proxy
        )

    def compute_commutator_shear(self) -> dict[str, float]:
        """
        Compute commutator norms between all Determinator operators.

        This monitors the 'Jacobi Scar' - non-commutativity that prevents
        Symmetric Sinks and enables inter-generational mixing.
        Returns dict of operator pair -> commutator norm.
        """
        ops = self.determinator_ops
        names = list(ops.keys())
        shear = {}
        for i, name1 in enumerate(names):
            for name2 in names[i+1:]:
                comm_norm = ops[name1].commutator_norm(ops[name2])
                shear[f"[{name1},{name2}]"] = comm_norm
        return shear

    def monitor_adjoint_convergence(self) -> dict[str, float]:
        """
        Monitor adjoint convergence f* ⊣ f_* for each operator.

        Measures the gap between operator and its adjoint.
        Gap → 0 indicates convergence (stable fixed point).
        """
        gaps = {}
        for name, op in self.determinator_ops.items():
            adj = op.adjoint()
            gap = op.commutator_norm(adj) # type: ignore
            gaps[f"{name}†_gap"] = gap
        return gaps

    def compute_lagrangian(
        self,
        delta_field: np.ndarray,
        missing_field: np.ndarray,
        torsion_tensor: TorsionTensor,
        **kwargs: Any
    ) -> float:
        """Wrapper for compute_lagrangian function, using TorsionTensor."""
        from reality_compiler.field.lagrangian import compute_lagrangian
        # The 'Jacobi Scar' penalty derived from the Torsion Tensor components
        scar_penalty = np.sum(np.square(torsion_tensor.matrix))
        return compute_lagrangian(
            delta_field,
            missing_field,
            torsion_tensor,
            annihilation_energy=scar_penalty, # Pass scar_penalty as annihilation_energy
            **kwargs
        )
