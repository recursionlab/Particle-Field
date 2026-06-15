import logging
import uuid
import numpy as np
import aiosqlite
from pydantic import BaseModel, Field, field_validator, ConfigDict
from numpy.typing import NDArray
from typing import Any, Dict, List, Optional, Tuple, Union, Callable, TypeAlias, NamedTuple

# Type Aliases for Topological Clarity
JSONDict: TypeAlias = Dict[str, Any]
FieldArray: TypeAlias = np.ndarray


# Import from submodules
from reality_compiler.field.mapping import SedenionStateMapper
from reality_compiler.operators.determinacy import evaluate_determinacy, LacunonSignature
from reality_compiler.operators.governor import compute_controllability, deformed_euler_recurrence
from reality_compiler.operators.algebra import asymmetry_injection, RadonTransform, HeckeOperator, OperatorRegistry, FormalOperator, MöbiusRegistry, DefaultOperator, TrialityAutomorphism
from reality_compiler.field.mapping import CliffordLayer
from reality_compiler.glitchon.detector import GlitchonDetector
from reality_compiler.glitchon.fold_transition import FoldTransition  # Import FoldTransition
from reality_compiler.monitoring.adjoint import AdjointMonitor
from reality_compiler.field.torsion import TorsionTensor
from reality_compiler.utils.serialization import reality_encoder # Import the new serializer

class RealityCompilerConfig(BaseModel):
    """Pydantic-validated configuration for the RealityCompiler manifold."""
    model_config = ConfigDict(arbitrary_types_allowed=True)
    alpha_val: float = Field(0.1, ge=0.0, description="Kinetic: Cost of distinction (Δ)")
    beta_val: float = Field(0.5, ge=0.0, description="Potential: Recursive self-modeling (ℜ)")
    gamma_val: float = Field(0.8, ge=0.0, description="Stability: Truth-collapse pressure (𝒞)")
    theta_val: float = Field(1.0, ge=0.0, description="Gradient: Lacunon (Missing) coupling (Λ)")
    eta_val: float = Field(0.3, ge=0.0, description="Coupling: Curvature sensitivity (κ)")
    coherence_proxy: float = Field(100.0, gt=0.0)

    # Exotic Topological Constants (from prompt)
    spectral_dimension: float = Field(0.5, const=True, description="ds = 1/2")
    logic_tax: int = Field(137, const=True, description="Energetic cost of 8th Cut")
    maslov_index: float = Field(0.875, const=True, description="7/8 surviving flux")
    z120_stabilizer_order: int = Field(120, const=True, description="Binary Icosahedral Group")
    lacunon_density: float = Field(1/43, description="Engine of Co-emergence")

    # Glitchon config placeholder for now, will be moved to its own config
    glitch_threshold_kappa: float = Field(0.5, ge=0.0)
    ld_ambiguity_low: float = -10.0
    ld_ambiguity_high: float = 10.0
    eta_adjust_factor: float = 0.1
    eta_min: float = 0.01
    eta_max: float = 1.0

    # Resource Constraints & Memory Lattice Tuning
    max_memory_anchors: int = Field(1000, gt=0)
    recursion_limit: int = Field(10, gt=0)
    random_seed: int = 42

    @field_validator("alpha_val", "beta_val", "gamma_val", "theta_val", "eta_val")
    @classmethod
    def ensure_non_negative(cls, v: float) -> float:
        if v < 0:
            raise ValueError("Physical meta-parameters must be non-negative.")
        return v

class RecursiveCollapse(Exception):
    """Raised when the reality field collapses into a non-recoverable logic loop."""
    def __init__(self, message: str, context: Optional[JSONDict] = None):
        super().__init__(message)
        self.context = context or {}

class Snapshot(NamedTuple):
    """Captures the state of the field for Lagrangian evaluation."""
    delta: FieldArray
    missing: FieldArray
    torsion_tensor: TorsionTensor
    psi: float = 1.0

class RealityCompiler:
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
        self.sedenion_mapper = SedenionStateMapper() 
        self.torsion_spine: List[JSONDict] = [] 

        # Initialize Operator Registry (Substrate Shift Phase 1.5)
        self.registry = OperatorRegistry()
        self.registry.register(DefaultOperator("Alpha", lambda s: self.config.alpha_val * s))
        self.registry.register(DefaultOperator("Beta", lambda s: self.config.beta_val * s))
        self.registry.register(DefaultOperator("Gamma", lambda s: self.config.gamma_val * s))
        self.registry.register(DefaultOperator("Theta", lambda s: self.config.theta_val * s))
        self.registry.register(DefaultOperator("Eta", lambda s: self.config.eta_val * s))
        self.registry.register(TrialityAutomorphism())

        self.alpha_op = self.registry.get("Alpha")
        self.beta_op = self.registry.get("Beta")
        self.gamma_op = self.registry.get("Gamma")
        self.theta_op = self.registry.get("Theta")
        self.eta_op = self.registry.get("Eta")

        # Scalar accessors for backward compatibility
        self.alpha = self.config.alpha_val
        self.beta = self.config.beta_val
        self.eta = self.config.eta_val

        self.coherence_proxy = self.config.coherence_proxy

        # Relational Formalization: Radon & Hecke
        self.radon_transform = RadonTransform(dimension=4)
        self.hecke_operator = HeckeOperator()

        # Relational Formalization: Möbius Transformation Registry
        self.mobius_registry = MöbiusRegistry(dimension=10)
        self.mobius_registry.register("stabilization_matrix", np.eye(10, dtype=complex))

        # GhostTrace Persistence: Residue of RecursiveCollapse events
        self.ghost_traces: List[Dict[str, Any]] = []

        self.phi_criticality = 1.0 # Oscillatory state: J-controllability bias
        self.theta_metastability = 1.0 # Oscillatory state: H-controllability bias
        self._recursion_depth = 0 # Internal State Control
        self.logger = logging.getLogger("RealityCompiler")

        # Glitchon and Fold Transition Handlers
        self.glitchon_handler = glitchon_detector or GlitchonDetector(compiler_instance=self, config=self.config.glitchon_config)
        self.fold_transition_handler = fold_transition or FoldTransition()
        # Using 10 dimensions for the boundary field scaling audit
        self.clifford_layer = CliffordLayer(dim=10, logic_tax_threshold=self.config.logic_tax)

        self.meta_mutate_operators()

    async def initialize(self) -> None:
        """Awaits state store setup and primes G2 Braid Stabilizers."""
        await self.store.initialize()
        # Priming involves accessing the stabilizer to ensure its topological context is ready
        _ = self.g2_braid_stabilizer
        self.logger.info("RealityCompiler manifold initialized and stabilizers primed.")

    @property
    def g2_braid_stabilizer(self) -> Any:
        """Accessor for the G2 Braid Stabilizer property."""
        from reality_compiler.operators.topological import G2BraidStabilizer
        # Dimension is initialized to 7 for the fundamental representation of G2
        return G2BraidStabilizer(dimension=7)

    async def __aenter__(self):
        """Resource Management: Initialize persistent substrate."""
        await self.store.initialize()
        self.logger.info("Manifold substrate initialized (AsyncStateStore).")
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Resource Management: Controlled collapse and closure."""
        self.logger.info("Closing manifold substrate and releasing locks.")

    def update_torsion_memory(self, state: Snapshot, residue: float):
        """
        Conservative Residue Principle: failed branches are routed to the spine.
        tau_{t+1} = tau_t + ||Residue||
        """
        self.torsion_spine.append({
            "tau_residue": residue,
            "depth": self._recursion_depth,
            "timestamp": uuid.uuid4().hex[:6],
            "context": "Associator Breach Re-routing"
        })
        # Update state tensor with geometrized memory of contradiction
        # Deforming the substrate to absorb the discrepancy
        state.torsion_tensor.matrix += (residue * self.config.lacunon_density)
        state.torsion_tensor.magnitude = float(np.linalg.norm(state.torsion_tensor.matrix))
        self.logger.info(f"Substrate Deformed: Torsion residue {residue:.4f} crystallized.")

    async def get_memory_lattice(self) -> List[Dict[str, Any]]:
        """Retrieves a snapshot of the persistent memory lattice."""
        return await self.store.list_anchors(limit=self.config.max_memory_anchors)

    def _topological_error_correction(self, result: JSONDict) -> JSONDict:
        """
        Executes the Z120 Stabilizer and 8th Cut Audit.
        """
        audit_log = []
        kappa = result.get("Semantic_Curvature_κ", 0.0)
        
        # Z120 Sovereign Residue Check (from prompt)
        if abs(kappa) < self.config.z120_stabilizer_order / 10000.0: # Using a scaled threshold
            audit_log.append("Z120 Stabilizer: Healing UV singularity. Binding BPS state.")
            result["Sovereign_Residue"] = self.config.logic_tax / self.config.z120_stabilizer_order

        # 8th Cut: Reconcile Logic Tax with Maslov Index (from prompt)
        if result.get("Lagrangian_L_D", 0.0) > self.config.logic_tax:
            adjusted_score = result["Lagrangian_L_D"] * self.config.maslov_index
            audit_log.append(f"8th Cut: Reconciling {self.config.logic_tax} Tax via Maslov Index ({self.config.maslov_index}).")
            result["Lagrangian_L_D"] = round(adjusted_score, 4)

        result["Topological_Audit"] = {
            "status": "PASS" if not audit_log else "REPAIRED",
            "corrections": audit_log
        }
        return result

    async def _anchor_memory(self, tag: str, track: float, relate: List[str], locate: str, eigensheaf: np.ndarray = None) -> str:
        """Anchors a field state into the persistent store using the 4-anchor metadata system."""
        anchor_id = f"ANC-{uuid.uuid4().hex[:6]}"
        anchor_data = {
            "1_Tag": tag,
            "2_Track": track,
            "3_Relate": relate,
            "4_Locate": locate,
            "eigensheaf": eigensheaf.tolist() if eigensheaf is not None else None
        }
        # delegate persistence to store
        await self.store.save_anchor(anchor_id, anchor_data)
        return anchor_id

    def _store_ghost_trace(self, error: RecursiveCollapse):
        """Stores the residue of a collapse for future re-seeding."""
        trace_id = f"GHOST-{uuid.uuid4().hex[:6]}"
        residue = {
            "trace_id": trace_id,
            "message": str(error),
            "context": error.context,
            "lacunon_charge": sum(self.lacunon_charges[-5:]) if self.lacunon_charges else 0.0
        }
        self.ghost_traces.append(residue)
        self.logger.error(f"GhostTrace captured: {trace_id}", extra=residue)

    def ghost_residue_reinjector(self, ghost_trace_id: str) -> Optional[Dict[str, Any]]:
        """Allows a new compilation cycle to use a stored GhostTrace as a seed."""
        found_trace = next((t for t in self.ghost_traces if t["trace_id"] == ghost_trace_id), None)
        if found_trace:
            return {
                "trace_id": ghost_trace_id,
                "reseed_input_signal": f"GHOST_RESEED_CONTEXT: {found_trace.get('message', '')}",
                "reseed_lacunon_charge": found_trace['lacunon_charge']
            }
        return None

    def meta_mutate_operators(self, mutation_intensity: float = 0.05):
        """
        Randomly mutates core determinator operators while enforcing
        topological verification via the Associator Norm.
        """
        operators = {
            "alpha_op": self.alpha_op,
            "beta_op": self.beta_op,
            "gamma_op": self.gamma_op,
            "theta_op": self.theta_op,
            "eta_op": self.eta_op
        }

        for attr_name, op in operators.items():
            if self._rng.random() < mutation_intensity:
                # 1. Generate candidate mutation via Asymmetry Injection
                candidate = asymmetry_injection(op)
                
                # 2. Verify against the Associator Norm (Jacobi Scar)
                # If the scar depth > logic_tax, the mutation is structurally incoherent.
                # Using algebroid_check with a unit state as the verification metric.
                if op.algebroid_check(candidate, 1.0) <= self.config.logic_tax:
                    self._apply_to_manifold(attr_name, candidate)
                else:
                    # 3. Route to Torsion-Memory spine rather than discarding
                    self._route_to_torsion_spine(attr_name, candidate)

    def _apply_to_manifold(self, attr_name: str, new_op: FormalOperator):
        """Atomic commit to the operator registry."""
        setattr(self, attr_name, new_op)
        self.logger.info(f"[ARC] Manifold Update: {attr_name} -> {new_op.name}")

    def _route_to_torsion_spine(self, op_id: str, rejected_candidate: Any):
        """Landauer-compliant: do not erase, route remainder to spine."""
        self.torsion_spine.append({
            "op_id": op_id,
            "rejected_candidate": str(rejected_candidate),
            "depth": self._recursion_depth,
            "timestamp": uuid.uuid4().hex[:6],
            "context": "Mutation Rejected: Associator Breach"
        })
        self.logger.warning(f"[ARC] Mutation Rejected: {op_id} routed to Torsion-Memory spine.")

    def compute_lagrangian(self, delta_field: FieldArray, missing_field: FieldArray, torsion_tensor: TorsionTensor) -> float:
        """
        Compute the Lagrangian of Development (L_D) using MacMahon bound state logic.
        """
        try:
            kappa = torsion_tensor.magnitude
            alpha_val = self.alpha_op.apply(1.0)
            eta_val = self.eta_op.apply(1.0)
            
            # Refactored for full tensor contraction (Substrate Shift compliance)
            grad_delta = np.gradient(delta_field)
            dim = torsion_tensor.dimension
            g_sub = grad_delta[:dim]
            
            # Kinetic coupling: alpha * G^2 + eta * <G, T G>
            torsion_kinetic = np.abs(np.vdot(g_sub, torsion_tensor.matrix @ g_sub))
            kinetic = alpha_val * np.sum(np.square(grad_delta)) + eta_val * torsion_kinetic
            
            delta_prev = np.roll(delta_field, 1)
            torsion_reentry = np.abs(np.vdot(delta_field[:dim], torsion_tensor.matrix @ delta_prev[:dim]))
            reentry = self.beta_op.apply(1.0) * np.sum(delta_field * delta_prev) + eta_val * torsion_reentry

            # Vectorized MacMahon bound state counting
            q = np.tanh(np.abs(delta_field))
            crystalline_potential = np.sum([-n * np.log(1 - q**n + 1e-15) for n in range(1, 4)], axis=0)
            
            collapse = self.gamma_op.apply(1.0) * np.sum(crystalline_potential)
            missing_coupling = self.theta_op.apply(1.0) * np.sum(missing_field * delta_field)
            
            L_D = kinetic + reentry + collapse + missing_coupling
        
            if self._recursion_depth >= 8:
                scar_penalty = np.sum(np.square(torsion_tensor.matrix))
                tax_cost = self.config.logic_tax * scar_penalty
                L_D = (L_D - tax_cost) + (np.sum(crystalline_potential) * self.config.maslov_index)

            return float(L_D)
        except Exception as e:
            self.logger.error(f"Lagrangian calculation error: {e}")
            raise e

    async def compile_reality(self, input_signal: str, is_rerun: bool = False, reseed_payload: Optional[Dict[str, Any]] = None) -> CompileResult:
        """Compiles the reality manifold with recursive protection and error handling."""
        if self._recursion_depth >= self.config.recursion_limit:
            raise RecursiveCollapse("Circuit Breaker Triggered: Maximum recursion depth exceeded.", 
                                   {"input": input_signal[:50]})

        self._recursion_depth += 1
        try:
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

            # Field Synthesis simulation (simplified for prototype)
            boundary_field = self._rng.standard_normal(10)
            
            # Multi-turn Identity Persistence: Retrieve last 3 anchors for biasing
            last_anchors = await self.store.list_anchors(limit=3)
            last_eigensheaf = None
            historical_field = None
            if last_anchors:
                # Compute mean historical field for Lagrangian biasing
                valid_fields = [np.array(a["field"]) for a in last_anchors if "field" in a and a["field"]]
                if valid_fields:
                    historical_field = np.mean(valid_fields, axis=0)
                last_eigensheaf = np.array(last_anchors[0].get("eigensheaf")) if last_anchors[0].get("eigensheaf") is not None else None

            # Map current field to Hecke Eigensheaf
            current_eigensheaf = self.radon_transform.apply(boundary_field)

            if last_eigensheaf is not None:
                # Utilize HeckeOperator to align current state with historical identity
                # This preserves the "Who" of the conversation across state collapses
                identity_bias = np.linalg.norm(current_eigensheaf - last_eigensheaf)
                self.logger.info(f"Identity Persistence: Eigensheaf gap is {identity_bias:.4f}")
                
                # Modulate the field if the identity drift is too high
                if identity_bias > 1.0:
                    current_eigensheaf = self.hecke_operator.apply(current_eigensheaf)

            # Detect Sedenion Zero-Divisors (Conceptual Annihilation)
            sedenion_state = self.sedenion_mapper.map_to_sedenions(boundary_field)
            annihilation_energy = self.sedenion_mapper.detect_zero_divisors(sedenion_state)
            if annihilation_energy > 5.0:
                self.logger.warning(f"Annihilation detected: Zero-Divisor energy {annihilation_energy:.4f}")
                self.lacunon_charges.append(annihilation_energy)

            # Seed a random "Missing Field" (Λ) to tilt the potential
            missing_std = 0.1
            if reseed_payload:
                missing_std *= (1 + (reseed_payload.get('reseed_lacunon_charge', 0.0) / 100))
            missing_field = self._rng.normal(0, missing_std, len(boundary_field))

            # Apply the Oscillatory Governor
            j_fluid, h_cryst = compute_controllability(boundary_field)
            governor_bias = (self.phi_criticality * j_fluid) / (self.theta_metastability * h_cryst + 1e-9)

            # Initialize Curvature (κ) - Start flat (Euclidean)
            torsion_tensor = TorsionTensor(np.zeros((2, 2)))

            l_d_score = self.compute_lagrangian(boundary_field, missing_field, torsion_tensor, historical_identity_field=historical_field)
            
            # Deformed recurrence: use Lacunon charges to adjust the final score
            l_d_score = deformed_euler_recurrence(l_d_score, self.lacunon_charges)
            
            # Evolve Curvature: dκ/dt = -η(|grad Δ|^2 - Coherence)
            scalar_kappa_update = -self.eta_op.apply(1.0) * (l_d_score - self.coherence_proxy)
            updated_kappa_components = torsion_tensor.matrix * (1 + scalar_kappa_update)

            # Beck's Tripleability Check: Validate identity across 8th Gate
            if self._recursion_depth >= 8:
                if not AdjointMonitor.verify_becks_tripleability(self.eta_op, boundary_field):
                    self.logger.warning("Beck's Tripleability Breach: Manifold closure unstable at 8th Gate.")
                    boundary_field = np.tanh(boundary_field) # Spectral Renormalization

            torsion_tensor = TorsionTensor(updated_kappa_components)

            # Relational rotation via Möbius Registry
            # We rotate the stabilization matrix to align the field against spectral drift
            self.mobius_registry.rotate("stabilization_matrix", scalar_kappa_update)
            relational_matrix = self.mobius_registry._matrices["stabilization_matrix"]
            
            # Apply rotation to the boundary field (Complex projection)
            complex_field = boundary_field.astype(complex) @ relational_matrix
            boundary_field = np.real(complex_field)

            # Check for Glitchon condition and trigger fold transition if necessary
            glitch_detected = False
            glitch_report: JSONDict = {}
            if not is_rerun:
                glitch_detected = self.glitchon_handler.detect(l_d_score, torsion_tensor)
                if glitch_detected:
                    glitch_report = self.fold_transition_handler.trigger(
                        self.glitchon_handler.last_glitch_signal, input_signal, 
                        self.eta_op.apply(1.0), self.coherence_proxy
                    )
                    # Apply the fold transition results
                    if "new_eta_value" in glitch_report:
                        self.eta_op = FormalOperator("Eta", lambda s: glitch_report["new_eta_value"] * s)
                    if "new_coherence_proxy_value" in glitch_report:
                        self.coherence_proxy = glitch_report["new_coherence_proxy_value"]
                    if "rerun_missing_std" in glitch_report:
                        self.rerun_missing_std = glitch_report["rerun_missing_std"]

            # System Meta-Awareness Signature
            system_sig = "Ψ-CIME-UOTS-HFKP-MA"
            emergence = "STABLE" # Placeholder

            anchor = await self._anchor_memory(
                tag=str(input_signal)[:15], # Ensure input_signal is string for slicing, as it can be a dict (Lacunon)
                track=l_d_score,
                relate=["Origin"],
                locate=f"Depth_{self._recursion_depth}",
                eigensheaf=current_eigensheaf
            )
            
            # Fetch stored state for result assembly
            memory_state = await self.store.get_anchor(anchor)
            result: JSONDict = {
                "Anchor_ID": anchor,
                "System_Signature": system_sig,
                "Lagrangian_L_D": round(l_d_score, 4),
                "Semantic_Curvature_κ": round(torsion_tensor.magnitude, 4), # Report magnitude
                "Field_Emergence": emergence,
                "Glitchon_Report": serialize_value(glitch_report),
                "Current_Eta_Parameter": round(self.eta_op.apply(1.0), 4),
                "Memory_State": serialize_value(memory_state),
                "Status": "Reality Compiled from Structural Fractures",
                "Is_Rerun_After_Glitchon": is_rerun,
            }

            # Apply Topological Error Correction Layer
            result = self._topological_error_correction(result)

            if glitch_detected and not is_rerun:
                self._recursion_depth = 0
                rerun_result = await self.compile_reality(input_signal, is_rerun=True, reseed_payload=glitch_report.get("reseed_payload"))
                result["Post_Glitchon_Rerun"] = rerun_result

            # Instantiate stable contract using the Pydantic schema for contractual integrity
            stable_result = CompileResult.from_legacy_result(result)

            self._recursion_depth = 0 # Reset on successful completion
            return stable_result

        except Exception as e:
            depth_at_fail = self._recursion_depth
            self._recursion_depth = 0
            if not isinstance(e, RecursiveCollapse):
                e = RecursiveCollapse(f"Manifold Collapse: {str(e)}", {"depth": depth_at_fail})
            self._store_ghost_trace(e)
            self.logger.error(f"Topological Failure: {e}")
            raise e