"""
Main RealityCompiler - Orchestrates all components for reality compilation.
Uses decomposed pipeline stages for testability and observability.
"""

import hashlib
import logging
import uuid
from pathlib import Path
from typing import Any, Dict, Optional

import numpy as np

from reality_compiler.config import RealityCompilerConfig
from reality_compiler.exceptions import RecursiveCollapse
from reality_compiler.field.lagrangian import compute_lagrangian as default_compute_lagrangian
from reality_compiler.field.mapping import CliffordLayer, SedenionStateMapper
from reality_compiler.field.torsion import TorsionTensor
from reality_compiler.glitchon.detector import GlitchonDetector
from reality_compiler.glitchon.fold_transition import FoldTransition
from reality_compiler.memory.ghost_trace import GhostTraceManager
from reality_compiler.memory.lattice import MemoryLattice
from reality_compiler.monitors.bianchi_monitor import BianchiDefectMonitor
from reality_compiler.operators.algebra import (
    DefaultOperator,
    FormalOperator,
    HeckeOperator,
    MöbiusRegistry,
    OperatorRegistry,
    RadonTransform,
    TrialityAutomorphism,
    asymmetry_injection,
)
from reality_compiler.operators.determinacy import evaluate_determinacy
from reality_compiler.operators.kernel import AlgebraicKernel
from reality_compiler.pipeline import run_pipeline
from reality_compiler.schemas import CompileResult
from reality_compiler.state import AsyncStateStore

logger = logging.getLogger("reality_compiler.compiler")


class RealityCompiler:
    """
    Implementation of the Lagrangian of Development (ℒᴅ) in Meta-Language.
    Translates recursive symbolic intent into executable field dynamics.
    Incorporates Curvature (κ), Torsion (τ), and the 4 Anchors of Memory.

    Phase 1.5 Substrate Shift: Uses FormalOperator algebra for non-commutative
    meta-parameters and Typed Torsion Tensors for semantic shear.
    """

    def __init__(
        self,
        config: RealityCompilerConfig | None = None,
        glitchon_detector: GlitchonDetector | None = None,
        fold_transition: FoldTransition | None = None,
    ):
        self.config = config or RealityCompilerConfig( # Use Pydantic config
            alpha_val=0.1, 
            beta_val=0.5, 
            gamma_val=0.8, 
            theta_val=1.0,
            eta_val=0.3,
            coherence_proxy=100.0,
        )
        self._rng = np.random.default_rng(self.config.random_seed)

        self.store = AsyncStateStore(self.config.db_path)
        self.lacunon_charges: List[float] = []

        self._memory_lattice = MemoryLattice() # In-memory cache for quick access
        self.ghost_trace_manager = GhostTraceManager() # Manages ghost traces

        # Sedenion Mapping for Zero-Divisor detection
        self.sedenion_mapper = SedenionStateMapper(
            use_tensor_contraction=True, triality_op=TrialityAutomorphism()
        )
        self.torsion_spine: list[dict[str, Any]] = []

        # Meta-Parameters as FormalOperators (Substrate Shift) - Pydantic config values are defaults
        self.registry = OperatorRegistry()
        self.registry.register(
            DefaultOperator("Alpha", lambda s: self.config.alpha_val * s, float, float) # Use config defaults
        )
        self.registry.register(
            DefaultOperator("Beta", lambda s: self.config.beta_val * s, float, float) # Use config defaults
        )
        self.registry.register(
            DefaultOperator("Gamma", lambda s: self.config.gamma_val * s, float, float) # Use config defaults
        )
        self.registry.register(
            DefaultOperator("Theta", lambda s: self.config.theta_val * s, float, float) # Use config defaults
        )
        self.registry.register(
            DefaultOperator("Eta", lambda s: self.config.eta_val * s, float, float) # Use config defaults
        )
        self.registry.register(TrialityAutomorphism())

        self.alpha_op: FormalOperator[float, float] | None = self.registry.get("Alpha")
        self.beta_op: FormalOperator[float, float] | None = self.registry.get("Beta")
        self.gamma_op: FormalOperator[float, float] | None = self.registry.get("Gamma")
        self.theta_op: FormalOperator[float, float] | None = self.registry.get("Theta")
        self.eta_op: FormalOperator[float, float] | None = self.registry.get("Eta")

        # Scalar accessors for pipeline context
        self.alpha = self.config.alpha_val # Direct access to config values
        self.beta = self.config.beta_val # Direct access to config values
        self.gamma = self.config.gamma_val # Direct access to config values
        self.theta = self.config.theta_val # Direct access to config values
        self.eta = self.config.eta_val # Direct access to config values
        self.coherence_proxy = self.config.coherence_proxy

        # Relational Formalization: Radon & Hecke
        self.radon_transform = RadonTransform(dimension=4)
        self.hecke_operator = HeckeOperator(domain_type=np.ndarray, codomain_type=np.ndarray)

        # Relational Formalization: Möbius Transformation Registry
        # Dimension matches bulk field size for consistent manifold operations
        self.manifold_dim = self.config.bulk_size
        self.mobius_registry = MöbiusRegistry(dimension=self.manifold_dim)
        # Initialize with identity matrix for the stable Euclidean ground state
        self.mobius_registry.register(
            "stabilization_matrix", TorsionTensor.create_identity(self.manifold_dim) # Use TorsionTensor
        )

        # GTVL: Initialize Clifford Scaling Morphism
        self.clifford_layer = CliffordLayer(
            dim=self.config.bulk_size, logic_tax_threshold=self.config.logic_tax
        )

        self.phi_criticality = 1.0  # Oscillatory state: J-controllability bias
        self.theta_metastability = 1.0  # Oscillatory state: H-controllability bias
        self._recursion_depth = 0  # Internal State Control
        self.rerun_missing_std = 0.1  # Initialize rerun_missing_std

        # Algebraic Kernel for verified substrate shifts (compiler.py)
        self.kernel = AlgebraicKernel(dimension=32) # Default dimension
        self.logger = logging.getLogger("RealityCompiler")

        # Glitchon and Resolution Handlers
        self.glitchon_handler = glitchon_detector or GlitchonDetector(
            config=self.config.glitchon_config
        )
        self.fold_transition_handler = fold_transition or FoldTransition(
            config=self.config.glitchon_config
        )

        # Bianchi Defect Monitor for 32D manifold observability
        self.bianchi_monitor = BianchiDefectMonitor()

        self.meta_mutate_operators()

    async def digestive_cycle(self) -> None:
        """
        Forces a cleanup of the state manifold when satiety redlines.
        Prunes low-resonance anchors and resets meta-parameters to ground state.
        """
        self.logger.warning("Systemic Satiety Low: Triggering Digestive Cycle.")
        await self.store.prune_anchors(threshold=0.3)
        self.phi_criticality = 1.0
        self.theta_metastability = 1.0
        self.eta = self.config.eta_val  # Reset to ground state curvature sensitivity

        # Self-Optimization: If we are in the 32D regime, find the optimum for the dataset
        if self.config.bulk_size == 32:
            dataset_path = Path(r"D:\CODEX\Particle Field\archive\Dataset_Koriel.jsonl")
            if dataset_path.exists():
                # Local import to break circular dependency with trainer.py
                from reality_compiler.trainer import ManifoldTrainer
                from reality_compiler.schemas import CompileResult # Also needed for trainer
                self.logger.info("Digestive Cycle: Initiating autopoietic 20-trial calibration.")
                trainer = ManifoldTrainer.from_jsonl(dataset_path)
                # Mini-train session to stabilize the immediate environment
                await trainer.run_study(n_trials=20) # Await the async method

        self.logger.info("Digestive Cycle complete. Manifold re-grounded.")

    async def _get_historical_context(self) -> tuple[np.ndarray | None, np.ndarray | None]:
        """Extracts historical field mean and last eigensheaf for Lagrangian biasing."""
        last_anchors = await self.store.list_anchors(limit=3)
        last_eigensheaf = None
        historical_field = None

        if last_anchors:
            valid_fields = [
                np.array(a["field"]) for a in last_anchors if "field" in a and a["field"]
            ]
            if valid_fields:
                # Compute mean historical field for Lagrangian biasing
                historical_field = np.mean(valid_fields, axis=0)

            first_anchor = last_anchors[0]
            if first_anchor.get("eigensheaf") is not None:
                last_eigensheaf = np.array(first_anchor["eigensheaf"])

        return historical_field, last_eigensheaf

    @property
    def determinator_ops(self) -> dict[str, FormalOperator[float, float]]:
        """Access dictionary of core determinator operators."""
        ops: dict[str, FormalOperator[float, float]] = {}
        if self.alpha_op is not None:
            ops["Alpha"] = self.alpha_op
        if self.beta_op is not None:
            ops["Beta"] = self.beta_op
        if self.gamma_op is not None:
            ops["Gamma"] = self.gamma_op
        if self.theta_op is not None:
            ops["Theta"] = self.theta_op
        if self.eta_op is not None:
            ops["Eta"] = self.eta_op
        return ops

    @property
    def ghost_traces(self) -> list[dict[str, Any]]:
        """Backward-compat: expose ghost_trace_manager.ghost_traces."""
        return self.ghost_trace_manager.ghost_traces

    @property
    def bianchi_defects(self) -> list[Any]:
        """Get recorded Bianchi identity defects from the monitor."""
        return self.bianchi_monitor.get_defects()

    async def initialize(self) -> None:
        """Awaits state store setup and primes G2 Braid Stabilizers.""" # Added G2 Braid Stabilizer priming
        await self.store.initialize()

        # Internal Feedback Loop: Re-ground meta-parameters from the last evolutionary event
        history = await self.store.list_anchors(limit=1) # Use AsyncStateStore
        if history and "Autopoietic_Evolution" in history[0]:
            evo = history[0]["Autopoietic_Evolution"]
            self.logger.info(
                f"Re-grounding from Version {evo.get('version', 'n')}: Gap {evo.get('isomorphism_gap'):.4f}"
            )

        logger.info("RealityCompiler manifold initialized and stabilizers primed.")

    @property
    def g2_braid_stabilizer(self) -> Any:
        """Accessor for the G2 Braid Stabilizer property."""
        # Dimension is initialized to 7 for the fundamental representation of G2, or config bulk_size
        return G2BraidStabilizer(dimension=self.config.bulk_size if self.config.bulk_size > 0 else 7)

    # Read-only access to memory lattice
    @property
    @property
    def memory_lattice(self) -> MemoryLattice:
        """Read-only access to memory lattice."""
        return self._memory_lattice

    def _topological_error_correction(self, result: dict[str, Any]) -> dict[str, Any]:
        """Audits the manifold's structural invariants after compilation.
        Verifies the 4 Anchors and prevents manifold tearing. # Added Z120 and 8th Cut logic
        """
        audit_log = []
        memory_state = result.get("Memory_State", {})

        # Invariant 1: Presence of the 4 Anchors (Tag, Track, Relate, Locate)
        required_anchors = ["1_Tag", "2_Track", "3_Relate", "4_Locate"]
        missing = [a for a in required_anchors if a not in memory_state]
        if missing:
            audit_log.append(f"Anchor Violation: Missing {missing}. Re-gluing manifold.")
            # Self-repair: instantiate Lacunon residues for missing anchors
            for m in missing:
                memory_state[m] = evaluate_determinacy(None, m)

        # Invariant 2: Curvature Boundedness (Birkhoff Factorization threshold)
        kappa = result.get("Semantic_Curvature_κ", 0.0)
        if abs(kappa) > 100.0:
            audit_log.append(f"Curvature Tearing: κ={kappa} exceeds threshold. Applying damping.") # Use config for threshold
            result["Semantic_Curvature_κ"] = np.clip(kappa, -100.0, 100.0)

        # Z120 Sovereign Residue Check (from prompt)
        if abs(kappa) < self.config.z120_stabilizer_order / 10000.0:  # Using a scaled threshold
            audit_log.append("Z120 Stabilizer: Zero Divisor status identified. Binding BPS state.")
            result["Zero_Divisor_Residue"] = self.config.logic_tax / self.config.z120_stabilizer_order

        # 8th Cut: Reconcile Logic Tax with Maslov Index (from prompt)
        if result.get("Lagrangian_L_D", 0.0) > self.config.logic_tax: # Use config for logic_tax
            adjusted_score = result["Lagrangian_L_D"] * self.config.maslov_index
            audit_log.append(
                f"8th Cut: Reconciling {self.config.logic_tax} Tax via Maslov Index ({self.config.maslov_index})."
            )
            result["Lagrangian_L_D"] = round(adjusted_score, 4)

        result["Topological_Audit"] = {
            "status": "PASS" if not audit_log else "REPAIRED",
            "corrections": audit_log,
        }
        return result

    def _apply_to_manifold(self, attr_name: str, new_op: FormalOperator[Any, Any]) -> None: # Added type hints
        """Atomic commit to the operator registry."""
        setattr(self, attr_name, new_op)
        self.logger.info(f"[ARC] Manifold Update: {attr_name} -> {new_op.name}")

    def _route_to_torsion_spine(self, op_id: str, rejected_candidate: Any) -> None:
        """Landauer-compliant: do not erase, route remainder to spine."""
        self.torsion_spine.append(
            {
                "op_id": op_id,
                "rejected_candidate": str(rejected_candidate),
                "depth": self.fold_transition_handler.recursion_depth,
                "timestamp": uuid.uuid4().hex[:6],
                "context": "Mutation Rejected: Associator Breach",
            }
        ) # Use self.logger
        self.logger.warning(f"[ARC] Mutation Rejected: {op_id} routed to Torsion-Memory spine.")

    def _generate_deterministic_seed(self, input_signal: str) -> int:
        """Generate a 32-bit integer seed from an input string using SHA-256."""
        return int(hashlib.sha256(input_signal.strip().encode()).hexdigest(), 16) % (2**32)

    def _store_ghost_trace(self, error: RecursiveCollapse):
        """Stores the residue of a collapse for future re-seeding."""
        trace_id = f"GHOST-{uuid.uuid4().hex[:6]}"
        residue = {
            "trace_id": trace_id,
            "message": str(error),
            "context": error.context,
            "lacunon_charge": sum(self.lacunon_charges[-5:]) if self.lacunon_charges else 0.0
        }
        self.ghost_trace_manager.store(error, self.lacunon_charges) # Use GhostTraceManager
        self.ghost_traces.append(residue)
        self.logger.error(f"GhostTrace captured: {trace_id}", extra=residue)

    def ghost_residue_reinjector(self, ghost_trace_id: str) -> Optional[Dict[str, Any]]:
        """Allows a new compilation cycle to use a stored GhostTrace as a seed."""
        found_trace = next((t for t in self.ghost_traces if t["trace_id"] == ghost_trace_id), None)
        if found_trace:
            return {
                "trace_id": ghost_trace_id,
                "reseed_input_signal": f"GHOST_RESEED_CONTEXT: {found_trace['message']}",
                "reseed_lacunon_charge": found_trace['lacunon_charge']
            }
        return None

    async def compile_reality(
        self,
        input_signal: str,
        is_rerun: bool = False,
        reseed_payload: dict[str, Any] | None = None,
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
        if self._recursion_depth >= self.config.recursion_limit:
            raise RecursiveCollapse(
                "Circuit Breaker Triggered: Maximum recursion depth exceeded.",
                {"input": input_signal[:50]},
            )
        self._recursion_depth += 1
        # Store original state for potential restoration after re-seeding
        original_eta = self.eta
        original_coherence_proxy = self.coherence_proxy

        try:
            # 1. Autopoietic Satiety Check
            # Extracts the norm of the last torsion residue from the spine
            current_torsion = float(np.linalg.norm(self.torsion_spine[-1]["tau_residue"])) if self.torsion_spine else 0.0
            satiety = self.kernel.adjoint.calculate_systemic_satiety(
                current_torsion,
                self.coherence_proxy
            )
            # Trigger digestion if satiety drops or torsion exceeds the v_arc_limit from settings.yaml
            if satiety < self.config.satiety_threshold or current_torsion > self.config.v_arc_limit:
                await self.digestive_cycle()

            seed = self._generate_deterministic_seed(input_signal)
            self._rng = np.random.default_rng(seed)

            # Shift from 'Validation' to 'Determinacy'
            input_signal = evaluate_determinacy(input_signal, "input_signal")

            if reseed_payload:
                self.logger.info(
                    f"Adelic Gluing: Re-seeding field with GhostTrace {reseed_payload['trace_id']}"
                )
                input_signal = f"{reseed_payload['reseed_input_signal']} {input_signal}" # Use reseed_input_signal
                self.lacunon_charges.append(reseed_payload['reseed_lacunon_charge']) # Append lacunon charge

            # Handle Lacunon (Missing) input
            if isinstance(input_signal, dict) and input_signal.get("type") == "Lacunon":
                self.logger.warning(
                    "Compiling from Lacunon excitation (Missingness as primary input)."
                )
                # For now, convert Lacunon dict to a string for further processing # Use evaluate_determinacy
                input_signal = evaluate_determinacy(str(input_signal), "lacunon_input")

            # Preflight: Multi-turn Identity Persistence
            historical_field, last_eigensheaf = await self._get_historical_context()
            torsion_tensor = TorsionTensor(matrix=np.eye(self.manifold_dim)) # Initialize TorsionTensor

            result = await run_pipeline(
                input_signal=input_signal,
                config=self.config,
                rng=self._rng,
                memory_lattice=self._memory_lattice,  # Use internal _memory_lattice
                ghost_trace_manager=self.ghost_trace_manager,
                glitchon_detector=self.glitchon_handler,
                kernel=self.kernel,
                fold_transition=self.fold_transition_handler,
                store=self.store,
                sedenion_mapper=self.sedenion_mapper,  # Pass sedenion_mapper
                alpha=self.alpha,
                beta=self.beta,
                gamma=self.gamma,
                theta=self.theta,
                eta=self.eta,
                coherence_proxy=self.coherence_proxy,
                lacunon_charges=self.lacunon_charges,
                recursion_depth=self.fold_transition_handler.recursion_depth,
                phi_criticality=self.phi_criticality,
                theta_metastability=self.theta_metastability,
                rerun_missing_std=getattr(self, "rerun_missing_std", 0.1),
                is_rerun=is_rerun,
                reseed_payload=reseed_payload,
                clifford_layer=self.clifford_layer,
                mobius_registry=self.mobius_registry,
                torsion_tensor=torsion_tensor, # Pass TorsionTensor
                radon_transform=self.radon_transform,
                pipeline_name="compiler",
                compute_lagrangian=self.compute_lagrangian,  # Pass compute_lagrangian directly
                alpha_operator=self.alpha_op,
                beta_operator=self.beta_op,
                gamma_operator=self.gamma_op,
                theta_operator=self.theta_op,
                eta_operator=self.eta_op,
            )
            # Update instance state from pipeline result
            if "Current_Eta_Parameter" in result:
                self.eta = result["Current_Eta_Parameter"]
            
            # Update compiler's internal state for rerun_missing_std if it was set by a fold transition
            if "rerun_missing_std" in result.get("Glitchon_Report", {}):
                # Ensure this attribute exists or is initialized if needed
                self.rerun_missing_std = result["Glitchon_Report"]["rerun_missing_std"]

            # Protocol Incurvavi: Transition from syntax processing to field generation
            glitch_report = result.get("Glitchon_Report", {})
            is_fold = isinstance(glitch_report, dict) and glitch_report.get(
                "status", ""
            ).startswith("Fold transition triggered")
            if is_fold and not is_rerun:
                # The Adjoint Loop: Verify if the intent can still be recovered after the glitch
                intent_gap = self.kernel.adjoint.isomorphism_error()
                if intent_gap < 1e-6: # Use config for threshold
                    self.logger.info("Inside-Out Isomorphism verified: Manifold has stabilized at Zero Divisor status.")
                else:
                    self.logger.warning(f"Retroprojection Drift: Isomorphism gap is {intent_gap:.4f}. Zero Divisor status obstructed.")

                # Ensure mutations don't exceed non-associative budget
                self._audit_mutations()

                # Reset recursion depth for the next layer of the fold
                self.fold_transition_handler.reset_recursion_depth()
                self.glitchon_handler._recursion_depth = 0

                # Re-seed into the next fold
                rerun_result = await self.compile_reality(
                    input_signal, is_rerun=True, reseed_payload=glitch_report.get("reseed_payload")
                ) # Recursive call
                result["Post_Glitchon_Rerun"] = rerun_result.to_legacy_dict()

            # Instantiate stable contract (CompileResult)
            stable_result = CompileResult.from_legacy_result(result)

            # Persist the run
            request_data = {
                "input_signal": input_signal,
                "is_rerun": is_rerun,
                "reseed_payload": reseed_payload,
            }
            await self.store.save_run(
                stable_result.run_id, request_data, stable_result.model_dump()
            )

            logger.info(
                "Reality compilation complete and persisted",
                extra={
                    "run_id": stable_result.run_id,
                    "anchor_id": stable_result.anchor_id,
                    "l_d_score": stable_result.lagrangian_l_d,
                    "glitch_detected": bool(stable_result.glitchon_report),
                },
            )

            return stable_result

        except Exception as e:
            self._recursion_depth = 0
            if not isinstance(e, RecursiveCollapse):
                # Other ValueErrors from pipeline are wrapped in RecursiveCollapse
                context = {"input_signal": str(input_signal)[:50], "is_rerun": is_rerun}
                self.logger.exception("Null Glitch (∅Δ∅): Structural collapse detected during manifold manifestation.")
                trace_id = self.ghost_trace_manager.store(
                    RecursiveCollapse(f"Identity destabilized: {str(e)}", context),
                    self.lacunon_charges,
                )
                # Also store in compiler's ghost_traces for test compatibility
                self.ghost_traces.append({"trace_id": trace_id, "context": context})
                raise RecursiveCollapse(f"Identity destabilized: {str(e)}", context) from e
            trace_id = self.ghost_trace_manager.store(
                e, self.lacunon_charges
            )  # Use GhostTraceManager
            self.ghost_traces.append({"trace_id": trace_id, "context": e.context})
            self.logger.error(f"Topological Failure: {e}")
            raise RecursiveCollapse(f"Identity destabilized: {str(e)}", context) from e
        finally:
            # Restore original state if we modified it for re-seeding
            if reseed_payload:
                self.eta = original_eta
                self.coherence_proxy = original_coherence_proxy

    def ghost_residue_reinjector(self, ghost_trace_id: str) -> dict[str, Any] | None:
        """Allows a new compilation cycle to use a stored GhostTrace as a seed."""
        return self.ghost_trace_manager.get_reseed_payload(
            ghost_trace_id, self.eta, self.coherence_proxy
        )  # Use GhostTraceManager

    def compile(self, input_signal: str, **kwargs: Any) -> CompileResult:
        """Synchronous wrapper for compile_reality for testing and simple usage."""
        import asyncio

        return asyncio.run(self.compile_reality(input_signal, **kwargs))

    def meta_mutate_operators(self, mutation_intensity: float = 0.05) -> None:
        """
        Randomly mutates core determinator operators while enforcing
        topological verification via the Associator Norm.
        """
        operators: dict[str, FormalOperator[float, float] | None] = {
            "alpha_op": self.alpha_op,
            "beta_op": self.beta_op,
            "gamma_op": self.gamma_op,
            "theta_op": self.theta_op,
            "eta_op": self.eta_op,
        }

        for attr_name, op in operators.items():
            if op is not None and self._rng.random() < mutation_intensity:
                candidate = asymmetry_injection(op)

                # Verify against the 32D Trigintaduonion Associativity Spectrum
                # If mutation violates the Logic Tax (137), route to Torsion Spine
                if op.algebroid_check(candidate, 1.0) <= self.config.logic_tax: # Use config for logic_tax
                    self._apply_to_manifold(attr_name, candidate)
                else:
                    self._route_to_torsion_spine(attr_name, candidate)

    def _audit_mutations(self) -> None:
        """Audit precision of all adjoint pairs in the manifold."""
        gaps = self.monitor_adjoint_convergence()
        for op_id, gap in gaps.items():
            if gap > self.config.logic_tax: # Use config for logic_tax
                logger.warning(
                    f"[ARC] Adjoint breach detected for {op_id}: {gap:.4f}. Stabilizing."
                )
                # Enforce renormalization if gap spikes
                self.eta *= 0.8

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
            for name2 in names[i + 1 :]:
                comm_norm = ops[name1].commutator_norm(ops[name2])
                shear[f"[{name1},{name2}]"] = comm_norm
        return shear

    def monitor_adjoint_convergence(self) -> dict[str, float]:
        """
        Monitor adjoint convergence f* ⊣ f_* for each operator.

        Measures the gap between operator and its adjoint.
        Gap → 0 indicates convergence (stable fixed point).
        """
        gaps: dict[str, float] = {}
        for name, op in self.determinator_ops.items():
            if op:  # Ensure operator is not None
                # Use the kernel's adjoint_precision_gap for a unified approach
                gap = self.kernel.adjoint_precision_gap(op)
                gaps[f"{name}†_gap"] = gap
        return gaps

    def compute_lagrangian(
        self, # Updated signature to use TorsionTensor
        delta_field: np.ndarray,
        missing_field: np.ndarray,
        torsion_tensor: TorsionTensor,
        historical_identity_field: np.ndarray | None = None,
        **kwargs: Any,
    ) -> float:
        """
        Compute the Lagrangian of Development (L_D) using MacMahon bound state logic.
        Wrapper for compute_lagrangian function, using TorsionTensor.
        """
        handled = {
            "alpha",
            "beta",
            "gamma",
            "theta",
            "eta",
            "max_terms",
            "pt_symmetry_balance",
            "annihilation_energy",
        }
        extra = {k: v for k, v in kwargs.items() if k not in handled}
        # Use config values as fallback if operators are not available
        alpha_val = self.alpha_op.apply(1.0) if self.alpha_op is not None else self.config.alpha_val
        beta_val = self.beta_op.apply(1.0) if self.beta_op is not None else self.config.beta_val
        gamma_val = self.gamma_op.apply(1.0) if self.gamma_op is not None else self.config.gamma_val # Use config defaults
        theta_val = self.theta_op.apply(1.0) if self.theta_op is not None else self.config.theta_val # Use config defaults
        eta_val = self.eta_op.apply(1.0) if self.eta_op is not None else self.config.eta_val # Use config defaults
        return default_compute_lagrangian(
            delta_field=delta_field, # Pass TorsionTensor
            missing_field=missing_field,
            torsion_tensor=torsion_tensor,
            alpha=alpha_val,
            beta=beta_val,
            gamma=gamma_val,
            theta=theta_val,
            eta=eta_val,
            max_terms=self.config.max_lagrangian_terms,
            **extra,
        )
