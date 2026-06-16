"""
Main RealityCompiler - Orchestrates all components for reality compilation.
Uses decomposed pipeline stages for testability and observability.
"""
import hashlib
import logging
from typing import Any, List, Dict, Optional

import aiosqlite
import numpy as np

from reality_compiler.config import RealityCompilerConfig, get_32d_config
from reality_compiler.exceptions import RecursiveCollapse, ConfigurationError
from reality_compiler.field.torsion import TorsionTensor
from reality_compiler.glitchon.detector import GlitchonDetector
from reality_compiler.glitchon.fold_transition import FoldTransition # Import FoldTransition
from reality_compiler.memory.ghost_trace import GhostTraceManager
from reality_compiler.memory.lattice import MemoryLattice
from reality_compiler.field.mapping import CliffordLayer # GTVL Scaling Morphism
from reality_compiler.operators.algebra import create_determinator_operators, RadonTransform, MöbiusRegistry
from reality_compiler.pipeline import run_pipeline
from reality_compiler.state import SQLiteStateStore, AsyncStateStore
from reality_compiler.schemas import CompileResult
from reality_compiler.field.mapping import SedenionStateMapper
from reality_compiler.operators.determinacy import evaluate_determinacy
from reality_compiler.operators.governor import compute_controllability, deformed_euler_recurrence
from reality_compiler.operators.algebra import asymmetry_injection, RadonTransform, HeckeOperator, OperatorRegistry, FormalOperator, MöbiusRegistry, DefaultOperator, TrialityAutomorphism
from reality_compiler.operators.adjoint import AdjointMonitor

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
                 config: Optional[RealityCompilerConfig] = None,
                 glitchon_detector: Optional[GlitchonDetector] = None,
                 fold_transition: Optional[FoldTransition] = None
                ):
        self.config = config or RealityCompilerConfig(alpha_val=0.1, beta_val=0.5, gamma_val=0.8, theta_val=1.0, eta_val=0.3, coherence_proxy=100.0)
        self._rng = np.random.default_rng(self.config.random_seed)

        self.store = AsyncStateStore(self.config.db_path)
        self.lacunon_charges: List[float] = []

        # Sedenion Mapping for Zero-Divisor detection
        self.sedenion_mapper = SedenionStateMapper(use_tensor_contraction=True, triality_op=TrialityAutomorphism())
        self.torsion_spine: List[Dict[str, Any]] = []

        # Meta-Parameters as FormalOperators (Substrate Shift)
        # Replaces scalar alpha, beta, gamma, theta, eta with operator algebra
        self.registry = OperatorRegistry()
        self.registry.register(DefaultOperator("Alpha", lambda s: self.config.alpha_val * s, float, float))
        self.registry.register(DefaultOperator("Beta", lambda s: self.config.beta_val * s, float, float))
        self.registry.register(DefaultOperator("Gamma", lambda s: self.config.gamma_val * s, float, float))
        self.registry.register(DefaultOperator("Theta", lambda s: self.config.theta_val * s, float, float))
        self.registry.register(DefaultOperator("Eta", lambda s: self.config.eta_val * s, float, float))
        self.registry.register(TrialityAutomorphism())

        self.alpha_op = self.registry.get("Alpha")
        self.beta_op = self.registry.get("Beta")
        self.gamma_op = self.registry.get("Gamma")
        self.theta_op = self.registry.get("Theta")
        self.eta_op = self.registry.get("Eta")

        # Scalar accessors for pipeline context
        self.alpha = self.config.alpha_val
        self.beta = self.config.beta_val
        self.gamma = self.config.gamma_val
        self.theta = self.config.theta_val
        self.eta = self.config.eta_val
        self.coherence_proxy = self.config.coherence_proxy

        # Relational Formalization: Radon & Hecke
        self.radon_transform = RadonTransform(dimension=4)
        self.hecke_operator = HeckeOperator()

        # Relational Formalization: Möbius Transformation Registry
        # Standardizing on 16D Base Manifold per settings.yaml
        self.manifold_dim = 16
        self.mobius_registry = MöbiusRegistry(dimension=self.manifold_dim)
        # Initialize with identity matrix for the stable Euclidean ground state
        self.mobius_registry.register("stabilization_matrix", TorsionTensor.create_identity(self.manifold_dim))

        # GTVL: Initialize Clifford Scaling Morphism
        self.clifford_layer = CliffordLayer(dim=self.manifold_dim, logic_tax_threshold=self.config.logic_tax)

        # GhostTrace Persistence: Residue of RecursiveCollapse events
        self.ghost_traces: List[Dict[str, Any]] = []

        self.phi_criticality = 1.0 # Oscillatory state: J-controllability bias
        self.theta_metastability = 1.0 # Oscillatory state: H-controllability bias
        self._recursion_depth = 0 # Internal State Control
        self.logger = logging.getLogger("RealityCompiler")

        # Glitchon and Fold Transition Handlers
        # Removed compiler_instance from GlitchonDetector init as it's not in its signature
        self.glitchon_handler = glitchon_detector or GlitchonDetector(config=self.config.glitchon_config)
        self.fold_transition_handler = fold_transition or FoldTransition(config=self.config.glitchon_config)

        self.meta_mutate_operators()

    async def _get_historical_context(self) -> tuple[Optional[np.ndarray], Optional[np.ndarray]]:
        """Extracts historical field mean and last eigensheaf for Lagrangian biasing."""
        last_anchors = await self.store.list_anchors(limit=3)
        last_eigensheaf = None
        historical_field = None
        
        if last_anchors:
            valid_fields = [np.array(a["field"]) for a in last_anchors if "field" in a and a["field"]]
            if valid_fields:
                # Compute mean historical field for Lagrangian biasing
                historical_field = np.mean(valid_fields, axis=0)
            
            first_anchor = last_anchors[0]
            if first_anchor.get("eigensheaf") is not None:
                last_eigensheaf = np.array(first_anchor["eigensheaf"])
        
        return historical_field, last_eigensheaf

    async def initialize(self) -> None:
        """Awaits state store setup and primes G2 Braid Stabilizers."""
        await self.store.initialize()
        logger.info("RealityCompiler manifold initialized and stabilizers primed.")

    @property
    def g2_braid_stabilizer(self) -> Any:
        """Accessor for the G2 Braid Stabilizer property."""
        from reality_compiler.operators.topological import G2BraidStabilizer
        # Dimension is initialized to 7 for the fundamental representation of G2
        return G2BraidStabilizer(dimension=7)

    @property
    def memory_lattice(self) -> MemoryLattice:
        """Read-only access to memory lattice."""
        return self._memory_lattice

    def _topological_error_correction(self, result: Dict[str, Any]) -> Dict[str, Any]: # Changed to Dict[str, Any]
        """
        Audits the temple's structural invariants after compilation.
        Verifies the 4 Anchors and prevents manifold tearing.
        """
        audit_log = []
        memory_state = result.get("Memory_State", {})

        # Invariant 1: Presence of the 4 Anchors (Tag, Track, Relate, Locate)
        required_anchors = ["1_Tag", "2_Track", "3_Relate", "4_Locate"]
        missing = [a for a in required_anchors if a not in memory_state]
        if missing:
            audit_log.append(f"Anchor Violation: Missing {missing}. Re-gluing manifold.") # type: ignore
            # Self-repair: instantiate Lacunon residues for missing anchors
            for m in missing:
                memory_state[m] = evaluate_determinacy(None, m)

        # Invariant 2: Curvature Boundedness (Birkhoff Factorization threshold)
        kappa = result.get("Semantic_Curvature_κ", 0.0)
        if abs(kappa) > 100.0:
            audit_log.append(f"Curvature Tearing: κ={kappa} exceeds threshold. Applying damping.") # type: ignore
            result["Semantic_Curvature_κ"] = np.clip(kappa, -100.0, 100.0)

        # Z120 Sovereign Residue Check (from prompt)
        if abs(kappa) < self.config.z120_stabilizer_order / 10000.0: # Using a scaled threshold
            audit_log.append("Z120 Stabilizer: Healing UV singularity. Binding BPS state.")
            result["Sovereign_Residue"] = self.config.logic_tax / self.config.z120_stabilizer_order

        # 8th Cut: Reconcile Logic Tax with Maslov Index (from prompt)
        if result.get("Lagrangian_L_D", 0.0) > self.config.logic_tax:
            adjusted_score = result["Lagrangian_L_D"] * self.config.maslov_index # type: ignore
            audit_log.append(f"8th Cut: Reconciling {self.config.logic_tax} Tax via Maslov Index ({self.config.maslov_index}).")
            result["Lagrangian_L_D"] = round(adjusted_score, 4)

        result["Topological_Audit"] = {
            "status": "PASS" if not audit_log else "REPAIRED",
            "corrections": audit_log
        }
        return result

    def _apply_to_manifold(self, attr_name: str, new_op: FormalOperator) -> None:
        """Atomic commit to the operator registry.""" # type: ignore
        setattr(self, attr_name, new_op)
        logger.info(f"[ARC] Manifold Update: {attr_name} -> {new_op.name}")

    def _route_to_torsion_spine(self, op_id: str, rejected_candidate: Any) -> None:
        """Landauer-compliant: do not erase, route remainder to spine."""
        self.torsion_spine.append({
            "op_id": op_id,
            "rejected_candidate": str(rejected_candidate), # type: ignore
            "depth": self.fold_transition.recursion_depth, # Use fold_transition's depth
            "timestamp": uuid.uuid4().hex[:6],
            "context": "Mutation Rejected: Associator Breach"
        })
        logger.warning(f"[ARC] Mutation Rejected: {op_id} routed to Torsion-Memory spine.")

    def _generate_deterministic_seed(self, input_signal: str) -> int:
        """Generate a 32-bit integer seed from an input string using SHA-256."""
        return int(hashlib.sha256(input_signal.strip().encode()).hexdigest(), 16) % (2**32) # type: ignore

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
        if self._recursion_depth >= self.config.recursion_limit:
            raise RecursiveCollapse("Circuit Breaker Triggered: Maximum recursion depth exceeded.",
                                   {"input": input_signal[:50]})
        self._recursion_depth += 1
        # Store original state for potential restoration after re-seeding
        original_eta = self.eta
        original_coherence_proxy = self.coherence_proxy

        try:
            seed = self._generate_deterministic_seed(input_signal)
            self._rng = np.random.default_rng(seed)
            
            # Shift from 'Validation' to 'Determinacy'
            input_signal = evaluate_determinacy(input_signal, "input_signal")
            
            if reseed_payload:
                self.logger.info(f"Adelic Gluing: Re-seeding field with GhostTrace {reseed_payload['trace_id']}")
                input_signal = f"{reseed_payload['reseed_input_signal']} {input_signal}"
                self.lacunon_charges.append(reseed_payload['reseed_lacunon_charge'])

            # Handle Lacunon (Missing) input
            if isinstance(input_signal, dict) and input_signal.get("type") == "Lacunon":
                self.logger.warning("Compiling from Lacunon excitation (Missingness as primary input).")
                # For now, convert Lacunon dict to a string for further processing
                input_signal = f"LACUNON_EXCITATION:{input_signal.get('id', 'unknown')}"

            # Field Synthesis matched to Manifold Dimension
            boundary_field = self._rng.standard_normal(self.manifold_dim)
            
            # Preflight: Multi-turn Identity Persistence
            historical_field, last_eigensheaf = await self._get_historical_context()

            # Initialize Curvature (κ) - Start flat (Euclidean) matching field dimension
            torsion_tensor = TorsionTensor.create_identity(self.manifold_dim)

            result = await run_pipeline(
                input_signal=input_signal,
                config=self.config,
                rng=self._rng,
                memory_lattice=self._memory_lattice, # Use internal _memory_lattice
                ghost_trace_manager=self.ghost_trace_manager,
                glitchon_detector=self.glitchon_detector,
                fold_transition=self.fold_transition,
                sedenion_mapper=self.sedenion_mapper, # Pass sedenion_mapper
                alpha=self.alpha, # type: ignore
                beta=self.beta,
                gamma=self.gamma,
                theta=self.theta,
                eta=self.eta, # type: ignore
                coherence_proxy=self.coherence_proxy,
                lacunon_charges=self.lacunon_charges,
                recursion_depth=self.fold_transition.recursion_depth, # Pass recursion depth
                phi_criticality=self.phi_criticality, # type: ignore
                theta_metastability=self.theta_metastability,
                rerun_missing_std=getattr(self, "rerun_missing_std", 0.1),
                is_rerun=is_rerun,
                reseed_payload=reseed_payload,
                clifford_layer=self.clifford_layer,
                mobius_registry=self.mobius_registry,
                pipeline_name="compiler", # type: ignore
                compute_lagrangian=self.compute_lagrangian, # Pass compute_lagrangian directly
                alpha_operator=self.alpha_op,
                beta_operator=self.beta_op,
                gamma_operator=self.gamma_op,
                theta_operator=self.theta_op,
                eta_operator=self.eta_op,
            )

            # Update instance state from pipeline result
            if "Current_Eta_Parameter" in result: # type: ignore
                self.eta = result["Current_Eta_Parameter"]
            if "rerun_missing_std" in result.get("Glitchon_Report", {}): # type: ignore
                self.rerun_missing_std = result["Glitchon_Report"]["rerun_missing_std"]

            # Handle glitchon rerun by calling compile_reality again (for test compatibility)
            if result.get("Glitchon_Report", {}).get("glitch_detected") and not is_rerun: # type: ignore
                # Reset recursion depth after successful fold transition
                self.fold_transition.reset_recursion_depth()
                self.glitchon_detector._recursion_depth = 0
                rerun_result = await self.compile_reality(input_signal, is_rerun=True) # type: ignore
                result["Post_Glitchon_Rerun"] = rerun_result

            # Instantiate stable contract (CompileResult)
            stable_result = CompileResult.from_legacy_result(result)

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

        except Exception as e:
            depth_at_fail = self._recursion_depth
            self._recursion_depth = 0
            if not isinstance(e, RecursiveCollapse):
                # Other ValueErrors from pipeline are wrapped in RecursiveCollapse
                context = {"input_signal": str(input_signal)[:50], "is_rerun": is_rerun}
                logger.exception("Metamorphic Boundary Error: The field has collapsed.")
                self.ghost_trace_manager.store(
                    RecursiveCollapse(f"Identity destabilized: {str(e)}", context),
                    self.lacunon_charges
                )
                raise RecursiveCollapse(f"Identity destabilized: {str(e)}", context) from e
            self._store_ghost_trace(e)
            self.logger.error(f"Topological Failure: {e}")
            raise RecursiveCollapse(f"Identity destabilized: {str(e)}", context) from e
        finally:
            # Restore original state if we modified it for re-seeding
            if reseed_payload:
                self.eta = original_eta
                self.coherence_proxy = original_coherence_proxy

    def ghost_residue_reinjector(self, ghost_trace_id: str) -> dict[str, Any] | None:
        """Allows a new compilation cycle to use a stored GhostTrace as a seed."""
        found_trace = next((t for t in self.ghost_traces if t["trace_id"] == ghost_trace_id), None)
        if found_trace:
            return {
                "trace_id": ghost_trace_id,
                "reseed_input_signal": f"GHOST_RESEED_CONTEXT: {found_trace.get('message', '')}",
                "reseed_lacunon_charge": found_trace['lacunon_charge']
            }
        return None

    def meta_mutate_operators(self, mutation_intensity: float = 0.05): # Removed -> None type hint
        """
        Randomly mutates core determinator operators while enforcing
        topological verification via the Associator Norm.
        """
        operators = {
            "alpha_op": self.alpha_op, "beta_op": self.beta_op, "gamma_op": self.gamma_op,
            "theta_op": self.theta_op, "eta_op": self.eta_op
        }

        for attr_name, op in operators.items(): # type: ignore
            if self._rng.random() < mutation_intensity:
                candidate = asymmetry_injection(op)
                if op.algebroid_check(candidate, 1.0) <= self.config.logic_tax:
                    self._apply_to_manifold(attr_name, candidate)
                else:
                    self._route_to_torsion_spine(attr_name, candidate)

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
            for name2 in names[i+1:]: # type: ignore
                comm_norm = ops[name1].commutator_norm(ops[name2])
                shear[f"[{name1},{name2}]"] = comm_norm
        return shear

    def monitor_adjoint_convergence(self) -> dict[str, float]:
        """
        Monitor adjoint convergence f* ⊣ f_* for each operator.

        Measures the gap between operator and its adjoint. # type: ignore
        Gap → 0 indicates convergence (stable fixed point).
        """
        gaps = {}
        for name, op in self.determinator_ops.items():
            adj = op.adjoint()
            gap = op.commutator_norm(adj) # type: ignore
            gaps[f"{name}†_gap"] = gap
        return gaps

    def compute_lagrangian(self, delta_field: np.ndarray, missing_field: np.ndarray, torsion_tensor: TorsionTensor, historical_identity_field: Optional[np.ndarray] = None) -> float:
        """
        Compute the Lagrangian of Development (L_D) using MacMahon bound state logic.
        Wrapper for compute_lagrangian function, using TorsionTensor.
        """
        from reality_compiler.field.lagrangian import compute_lagrangian

        # Extract scalar values from operators
        try:
            kappa = torsion_tensor.magnitude
            alpha_val = self.alpha_op.apply(1.0) # type: ignore
            eta_val = self.eta_op.apply(1.0) # type: ignore
            
            # Refactored for full tensor contraction (Substrate Shift compliance)
            grad_delta = np.gradient(delta_field)
            dim = torsion_tensor.dimension
            g_sub = grad_delta[:dim]
            
            # Kinetic coupling: alpha * G^2 + eta * <G, T G>
            torsion_kinetic = np.abs(np.vdot(g_sub, torsion_tensor.matrix @ g_sub))
            kinetic = alpha_val * np.sum(np.square(grad_delta)) + eta_val * torsion_kinetic
            
            delta_prev = np.roll(delta_field, 1)
            torsion_reentry = np.abs(np.vdot(delta_field[:dim], torsion_tensor.matrix @ delta_prev[:dim]))
            reentry = self.beta_op.apply(1.0) * np.sum(delta_field * delta_prev) + eta_val * torsion_reentry # type: ignore

            # Vectorized MacMahon bound state counting
            q = np.tanh(np.abs(delta_field))
            crystalline_potential = np.sum([-n * np.log(1 - q**n + 1e-15) for n in range(1, 4)], axis=0)
            
            collapse = self.gamma_op.apply(1.0) * np.sum(crystalline_potential) # type: ignore
            missing_coupling = self.theta_op.apply(1.0) * np.sum(missing_field * delta_field) # type: ignore
            
            L_D = kinetic + reentry + collapse + missing_coupling
        
            if self._recursion_depth >= 8:
                scar_penalty = np.sum(np.square(torsion_tensor.matrix))
                tax_cost = self.config.logic_tax * scar_penalty
                L_D = (L_D - tax_cost) + (np.sum(crystalline_potential) * self.config.maslov_index)

            return float(L_D)
        except Exception as e:
            self.logger.error(f"Lagrangian calculation error: {e}")
            raise e
