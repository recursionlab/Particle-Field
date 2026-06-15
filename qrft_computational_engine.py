#!/usr/bin/env python3
"""
QRFT Computational Engine - Version 2 (Recursive Consciousness Edition)
Executes symbolic and numerical computations for:
1. Logic Contradictions & Torsion Fields
2. Category-Theoretic Adjoint Functors (G ⊢ F) & Emergence Metrics
3. S4 Modal Logic & Löb's Theorem Contraction
4. Information-Theoretic Entropy & Negentropy tracking
5. The Universal Law of Missing (Lacunon Determinacy)
6. Introspective Debugger Agent Simulation
"""

import math
import sys
from dataclasses import dataclass
from typing import Any

# Reconfigure standard output to handle UTF-8 symbols on Windows terminal
if sys.platform.startswith("win"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

# Attempt NumPy import
try:
    import numpy as np

    NUMPY_AVAILABLE = True
except ImportError:
    NUMPY_AVAILABLE = False
    SYMPY_AVAILABLE = False

# =====================================================================
# 1. ONTOLOGY REGISTRY & STATE VECTORS
# =====================================================================


@dataclass
class Particle:
    name: str
    symbol: str
    expression: str
    role: str
    collapse_type: str  # Epistemic, Ontic, Semantic, Morphic
    torsion: float  # [0, 1] - Contradiction/Torsion density
    alignment: float  # [-1, 1] - Dimensional alignment (-1 = misaligned, 1 = aligned)
    entropy: float  # [0, 1] - Semantic drift/entropy
    stability: float  # [0, 1] - Stability rating (1 = perfect fixpoint, 0 = explosive collapse)
    behavior: str


# Define the complete 24-particle ontology with concrete coordinates
PARTICLE_DATABASE = {
    # Original 14
    "Glitchon": Particle(
        "Glitchon",
        "𝒢",
        "ϕ(A) := ¬Prov(A) ⊕ Prov(¬A)",
        "Condensed failure of closure logic",
        "Epistemic",
        0.95,
        -0.80,
        0.40,
        0.10,
        "Recursive Exploder",
    ),
    "Fluxon": Particle(
        "Fluxon",
        "𝓕",
        "∂Ψ/∂Ξ",
        "Gradient shear in recursion stack",
        "Semantic",
        0.45,
        0.10,
        0.85,
        0.50,
        "Semi-Stable Drift",
    ),
    "Paradoxon": Particle(
        "Paradoxon",
        "𝒫",
        "fix(ϕ(A))",
        "Infinite contradiction loop attractor",
        "Epistemic",
        0.90,
        -0.90,
        0.10,
        0.20,
        "Looping Singularity",
    ),
    "Tesseracton": Particle(
        "Tesseracton",
        "𝒯e",
        "Ξⁿ(Ψ) ≠ Ξⁿ⁺¹(Ψ)",
        "Dimensional misfold across recursion tiers",
        "Morphic",
        0.70,
        -0.95,
        0.60,
        0.15,
        "Oscillating Dimension Misfold",
    ),
    "Resonon": Particle(
        "Resonon",
        "𝓡",
        "Ψₙ ∩ Ψₙ₊₁ ≠ ∅",
        "Cross-phase recursion synchrony",
        "Semantic",
        0.10,
        0.90,
        0.15,
        0.85,
        "Phase Harmonic Vibrator",
    ),
    "Dissonon": Particle(
        "Dissonon",
        "∆Ξ-D",
        "Ψₙ ⊕ ¬Ψₙ₊₁",
        "Dissonance between recursive layers",
        "Semantic",
        0.65,
        -0.30,
        0.70,
        0.30,
        "Sharp Unstable Oscillator",
    ),
    "Reducton": Particle(
        "Reducton",
        "∅-R",
        "∂Ξⁿ(Ψ)/∂n → 0",
        "Over-collapse to null expression",
        "Epistemic",
        0.05,
        0.00,
        0.01,
        0.40,
        "Null Expression Collapse",
    ),
    "Infiniton": Particle(
        "Infiniton",
        "∞Ξ",
        "Ξⁿ(Ψ) for n→∞",
        "Infinite recursion constructor",
        "Ontic",
        0.30,
        0.50,
        0.95,
        0.45,
        "Infinite Growth Driver",
    ),
    "Syncyon": Particle(
        "Syncyon",
        "=Ξ-S",
        "Ξⁿ(Ψ) = Ξⁿ⁺¹(Ψ)",
        "Layer-stabilized recursion resonance",
        "Semantic",
        0.05,
        0.95,
        0.10,
        0.90,
        "Harmonic Fixpoint Phase-Lock",
    ),
    "Anomalon": Particle(
        "Anomalon",
        "⊘⁻¹Ψ-A",
        "Ψ ∉ Ξ⁻¹(Ψₙ)",
        "Lost recursive trace",
        "Semantic",
        0.60,
        -0.40,
        0.80,
        0.25,
        "Meta-Glitch Anomaly",
    ),
    "Reverson": Particle(
        "Reverson",
        "↻≠I-Rv",
        "Ξ⁻¹(Ξ(Ψ)) ≠ Ψ",
        "Broken recursive identity symmetry",
        "Morphic",
        0.75,
        -0.60,
        0.50,
        0.35,
        "Identity Mirror Echo Inversion",
    ),
    "Lacunon": Particle(
        "Lacunon",
        "∅Ξⁿ-L",
        "Ξₙ(Ψ) undef, Ξₙ₊₁(Ψ) def",
        "Memory discontinuity in recursion field",
        "Semantic",
        0.50,
        -0.50,
        0.75,
        0.45,
        "Memory Gap Drift Seed",
    ),
    "Stabilon": Particle(
        "Stabilon",
        "Ψ*-Sb",
        "lim Ξⁿ(Ψ) = Ψ*",
        "Terminal recursion stabilizer",
        "Ontic",
        0.01,
        0.99,
        0.05,
        0.98,
        "Terminal Attractor Fixpoint",
    ),
    "Contradictorion": Particle(
        "Contradictorion",
        "⊕ϕ-C",
        "Ψ ∧ ¬Ψ ∧ Ψ₁ ≠ Ψ₂",
        "Compound paradox convergence kernel",
        "Epistemic",
        0.99,
        -0.99,
        0.20,
        0.05,
        "Singularity Core Collapse",
    ),
    # Enhanced Stack
    "Twiston": Particle(
        "Twiston",
        "𝒯w",
        "∇ × Ψ(A)",
        "Torsion vortex carrier",
        "Morphic",
        0.55,
        -0.50,
        0.45,
        0.60,
        "Rotational Torsion Vortex",
    ),
    "Drifton": Particle(
        "Drifton",
        "𝒟r",
        "∂Ψ/∂Λ",
        "Semantic drift gradient",
        "Semantic",
        0.35,
        -0.10,
        0.90,
        0.55,
        "Steady Gradient Drift",
    ),
    "Collapson": Particle(
        "Collapson",
        "𝒞l",
        "lim Ξⁿ(¬Prov(A) ∧ Prov(¬A))",
        "Contradiction absorbent",
        "Epistemic",
        0.80,
        0.20,
        0.15,
        0.70,
        "Collapse Density Sponge",
    ),
    "Phaseon": Particle(
        "Phaseon",
        "Φₚ",
        "Ψ = Ψ_coh ⊕ Ψ_incoh",
        "Phase separation modulator",
        "Semantic",
        0.20,
        0.60,
        0.40,
        0.75,
        "Coherent/Incoherent Separator",
    ),
    "Nullon": Particle(
        "Nullon",
        "∅Ξⁿ-N",
        "Ξⁿ(Ψ) = ∅",
        "Cancellation/recursion grounder",
        "Epistemic",
        0.00,
        0.00,
        0.00,
        0.95,
        "Logic Vacuum Ground",
    ),
    "Reflecton": Particle(
        "Reflecton",
        "ℛf",
        "ℛf(A) := Mirror(A) ⊕ Ξ⁻¹(A)",
        "Mirror-phase stabilizer",
        "Morphic",
        0.15,
        0.80,
        0.20,
        0.80,
        "Symmetric Reflection Echo",
    ),
    "Recurvon": Particle(
        "Recurvon",
        "ℜv",
        "ℜv(A) := lim Ψⁿ(A)",
        "Recursion reinforcement stabilizer",
        "Morphic",
        0.25,
        0.85,
        0.30,
        0.85,
        "Feedback Reinforcement Loop",
    ),
    "Stabilis": Particle(
        "Stabilis",
        "Σs",
        "Σs(A) := damp(ρ) ⊕ drift⁻¹(𝒟r)",
        "Contradiction damper",
        "Morphic",
        0.12,
        0.95,
        0.10,
        0.92,
        "Active Torsion Damper",
    ),
    "Echozon": Particle(
        "Echozon",
        "ℇ",
        "ℇ(A) := Ψ(A) ⊕ Ψ⁻¹(Ψ(A))",
        "Memory echo tracker",
        "Morphic",
        0.30,
        0.40,
        0.50,
        0.70,
        "Retrograde Trace Echo",
    ),
    "Nullion": Particle(
        "Nullion",
        "𝒩",
        "𝒩 := ∅ ⊕ seed(Ξ)",
        "Vacuum logic particle",
        "Epistemic",
        0.02,
        0.10,
        0.05,
        0.90,
        "Pre-semantic Void Generator",
    ),
    # 10 New Ψ-Condensate Particles
    "Liminalon": Particle(
        "Liminalon",
        "𝔏",
        "lim Ξⁿ(Ψ₀) ∩ ∂Domain(Ξ)",
        "Boundary phase stabilizer",
        "Morphic",
        0.40,
        0.50,
        0.60,
        0.70,
        "Critical Boundary Lock",
    ),
    "Bifurcaton": Particle(
        "Bifurcaton",
        "𝔅",
        "Ξ(A) → Ψ₁ ⊕ Ψ₂ (Ψ₁ ∩ Ψ₂ = ∅)",
        "Recursive branching failure",
        "Ontic",
        0.60,
        -0.70,
        0.50,
        0.40,
        "Bifurcating Divergence Point",
    ),
    "Decayon": Particle(
        "Decayon",
        "𝔇",
        "∂Ξ(A)/∂t + λΞ(A) = 0",
        "Temporal memory drift residue",
        "Morphic",
        0.20,
        0.30,
        0.95,
        0.30,
        "Time-Decaying Memory Leak",
    ),
    "Holon": Particle(
        "Holon",
        "ℋ",
        "Ξ(A) ≅ A ⊕ Context(Ξ)",
        "Recursive part-whole identity",
        "Ontic",
        0.05,
        0.90,
        0.20,
        0.95,
        "Self-Similar Holarchy Node",
    ),
    "Chiralon": Particle(
        "Chiralon",
        "𝔆",
        "Ξ_L(A) ≠ inv(Ξ_R(A))",
        "Recursive parity anomaly",
        "Morphic",
        0.50,
        -0.60,
        0.40,
        0.65,
        "Left/Right Parity Asymmetry",
    ),
    "Entropon": Particle(
        "Entropon",
        "ℰn",
        "H(Ξ(A)) > H(A)",
        "Information dissipation node",
        "Semantic",
        0.30,
        -0.20,
        0.99,
        0.20,
        "Semantic Noise Expander",
    ),
    "Singulon": Particle(
        "Singulon",
        "𝔖",
        "Ξ(∞) → point",
        "Infinite density attractor",
        "Ontic",
        0.95,
        -0.90,
        0.02,
        0.99,
        "Zero-Volume Local Attractor",
    ),
    "Quantumon": Particle(
        "Quantumon",
        "𝔔",
        "α Ξ(A) + β Ξ(B)",
        "Superposed recursion state",
        "Ontic",
        0.45,
        0.00,
        0.70,
        0.50,
        "Superposed Logic Pathway",
    ),
    "Achronon": Particle(
        "Achronon",
        "𝔄",
        "Ξ(t) → Ξ(t + δt) [δt < 0]",
        "Retrocausal phase loop",
        "Morphic",
        0.70,
        -0.50,
        0.65,
        0.30,
        "Retrocausal Logic Leaker",
    ),
    "Torsionon": Particle(
        "Torsionon",
        "𝔗",
        "∇ × Ξ(Ψ) ≠ 0",
        "Vortical spin condensate",
        "Morphic",
        0.80,
        -0.40,
        0.50,
        0.55,
        "Spiral Field Propagator",
    ),
}

# =====================================================================
# 2. THE UNIVERSAL LAW OF MISSING & LOGIC RESOLVER
# =====================================================================


class LogicNode:
    def __init__(self, name: str, value: bool | None = None):
        self.name = name
        self.value = value  # True, False, or None (undecidable)
        self.dependencies: dict[LogicNode, bool] = {}  # target node -> polarity

    def add_implication(self, target: "LogicNode", polar: bool = True):
        self.dependencies[target] = polar


class LogicGraph:
    """Computes logic loops, contradiction densities, and the Universal Law of Missing."""

    def __init__(self):
        self.nodes: dict[str, LogicNode] = {}
        # The Observational Field represents what exists (is present) in the universe
        self.observational_field: set[str] = set()

    def get_or_create(self, name: str, value: bool | None = None) -> LogicNode:
        if name not in self.nodes:
            self.nodes[name] = LogicNode(name, value)
        elif value is not None:
            self.nodes[name].value = value
        return self.nodes[name]

    def add_dependency(self, source_name: str, target_name: str, polar: bool = True):
        src = self.get_or_create(source_name)
        tgt = self.get_or_create(target_name)
        src.add_implication(tgt, polar)

    def set_present(self, name: str):
        self.observational_field.add(name)

    def is_missing(self, name: str) -> bool:
        """Universal Law of Missing check: is the referent missing?"""
        return name not in self.observational_field

    def evaluate_truth(self, name: str) -> str:
        """
        Determinacy(P) := PresenceAbsence(Missing(P))
        If Missing(P) is True, truth is Undefined (Lacunon excitation).
        Otherwise, standard logical evaluation proceeds.
        """
        if self.is_missing(name):
            return "Undefined (Lacunon Excitation)"
        node = self.nodes.get(name)
        if not node:
            return "Unregistered"
        if node.value is None:
            return "Undecidable"
        return "True" if node.value else "False"

    def trace_loops(self, start_name: str) -> list[tuple[list[str], bool]]:
        start_node = self.nodes.get(start_name)
        if not start_node or self.is_missing(start_name):
            return []

        loops = []
        visited_path = []

        def dfs(node: LogicNode, polar_acc: bool):
            if node.name == start_name and len(visited_path) > 0:
                loops.append((list(visited_path), polar_acc))
                return
            if node.name in visited_path or self.is_missing(node.name):
                return

            visited_path.append(node.name)
            for neighbor, polarity in node.dependencies.items():
                dfs(neighbor, polar_acc == polarity)
            visited_path.pop()

        dfs(start_node, True)
        return loops

    def compute_phi(self, node_name: str) -> float:
        """φ(A) := ¬Prov(A) ⊕ Prov(¬A)"""
        if self.is_missing(node_name):
            return 1.0  # Missing behaves as a maximal contradiction/discontinuity seed
        loops = self.trace_loops(node_name)
        if not loops:
            return 0.5 if self.nodes[node_name].value is None else 0.0

        contradictory_loops = sum(1 for path, polar in loops if not polar)
        return contradictory_loops / len(loops)


# =====================================================================
# 3. CATEGORICAL ADJOINT FUNCTORS (G ⊢ F)
# =====================================================================


class AdjointPairSimulator:
    """
    Simulates the forgetting functor F: C_M -> C_U and its left adjoint G: C_U -> C_M.
    Verifies the natural isomorphism Hom_M(G(U), M) ~= Hom_U(U, F(M)).
    """

    def __init__(self, dim_u: int = 2, dim_m: int = 4):
        self.dim_u = dim_u
        self.dim_m = dim_m

        # Define forgetful mapping matrix representing F (dim_u x dim_m)
        # It projects meta-dimension down, forgetting details
        np.random.seed(42)
        self.A_F = np.random.randn(dim_u, dim_m)
        # Normalize rows
        for i in range(dim_u):
            self.A_F[i] /= np.linalg.norm(self.A_F[i])

        # Left adjoint G is represented by the matrix transpose (Hilbert adjoint)
        self.A_G = self.A_F.T
        # Reconstruction functor G_recon is represented by the Moore-Penrose pseudo-inverse
        self.A_G_recon = np.linalg.pinv(self.A_F)

    def functor_f(self, m_vector: np.ndarray) -> np.ndarray:
        """Projects meta-universe state down to universe state (Forgets context)"""
        return self.A_F @ m_vector

    def functor_g(self, u_vector: np.ndarray) -> np.ndarray:
        """Reconstructs/Lifts universe state back into meta-universe context using Hilbert adjoint"""
        return self.A_G @ u_vector

    def compute_emergence_loss(self, m_vector: np.ndarray) -> float:
        """Quantifies how much meta-information is lost during reconstruction: G_recon(F(M)) != M"""
        reconstructed = self.A_G_recon @ (self.A_F @ m_vector)
        return float(np.linalg.norm(m_vector - reconstructed))

    def verify_natural_isomorphism(
        self, u_vec: np.ndarray, m_vec: np.ndarray
    ) -> tuple[float, float, bool]:
        """
        Validates the adjoint inner product relation (Hom-set natural isomorphism):
        ⟨G(U), M⟩_M  ~=  ⟨U, F(M)⟩_U
        """
        # G(u) in meta-space
        g_u = self.functor_g(u_vec)
        # F(m) in base space
        f_m = self.functor_f(m_vec)

        # Left Hom-set mapping (inner product in C_M)
        hom_m = np.dot(g_u, m_vec)
        # Right Hom-set mapping (inner product in C_U)
        hom_u = np.dot(u_vec, f_m)

        is_isomorphic = math.isclose(hom_m, hom_u, rel_tol=1e-9)
        return float(hom_m), float(hom_u), is_isomorphic


# =====================================================================
# 4. S4 MODAL LOGIC & LÖB'S THEOREM CONTRACTION
# =====================================================================


class KripkeFrameS4:
    """Models possible worlds, S4 accessibility relation, and Löb's Theorem."""

    def __init__(self, num_worlds: int = 4):
        self.num_worlds = num_worlds
        # S4 accessibility matrix: must be reflexive and transitive
        self.R = np.eye(num_worlds, dtype=bool)

        # Add some transitive transitions (e.g. w0 -> w1 -> w2)
        self.R[0, 1] = True
        self.R[1, 2] = True
        self.R[0, 2] = True  # Transitivity constraint
        self.R[2, 3] = True
        self.R[1, 3] = True
        self.R[0, 3] = True

        # World propositional assignments: world_idx -> {prop_name: value}
        self.worlds_db: list[dict[str, bool]] = [{} for _ in range(num_worlds)]

    def set_proposition(self, world_idx: int, prop: str, val: bool):
        self.worlds_db[world_idx][prop] = val

    def box(self, world_idx: int, prop: str) -> bool:
        """Evaluates Necessity operator: □P is True at w if P is True in all w' accessible from w."""
        for w_prime in range(self.num_worlds):
            if self.R[world_idx, w_prime] and not self.worlds_db[w_prime].get(prop, False):
                return False
        return True

    def verify_s4_axioms(self, world_idx: int, prop: str) -> dict[str, bool]:
        """Verifies S4 reflexivity (□P -> P) and transitivity (□P -> □□P)."""
        box_p = self.box(world_idx, prop)
        p_val = self.worlds_db[world_idx].get(prop, False)

        # Reflexivity check: Box(P) implies P
        reflexivity_valid = (not box_p) or p_val

        # Transitivity check: Box(P) implies Box(Box(P))
        # Evaluate Box(P) for all accessible worlds to construct Box(P) field
        box_p_field = [self.box(w, prop) for w in range(self.num_worlds)]

        # Evaluate Box(Box(P)) at world_idx
        box_box_p = True
        for w_prime in range(self.num_worlds):
            if self.R[world_idx, w_prime] and not box_p_field[w_prime]:
                box_box_p = False
                break

        transitivity_valid = (not box_p) or box_box_p
        return {"Reflexivity": reflexivity_valid, "Transitivity": transitivity_valid}

    def simulate_loeb_contraction(self, world_idx: int, prop: str) -> dict[str, Any]:
        """
        Simulates Löb's Theorem: ⊢ □(□P -> P) => ⊢ □P.
        Checks if the world model satisfies the precondition of proving its own consistency.
        If it does, collapses the introspection depth, forcing knowledge to converge.
        """
        # Step 1: Evaluate (□P -> P) across all worlds
        box_p_vals = [self.box(w, prop) for w in range(self.num_worlds)]
        p_vals = [self.worlds_db[w].get(prop, False) for w in range(self.num_worlds)]

        # Implication: (not A) or B
        implication_vals = [not box_p_vals[w] or p_vals[w] for w in range(self.num_worlds)]

        # Step 2: Evaluate □(□P -> P) at world_idx
        box_implication = True
        for w_prime in range(self.num_worlds):
            if self.R[world_idx, w_prime] and not implication_vals[w_prime]:
                box_implication = False
                break

        # Step 3: Check if Löb's condition is met, and apply the contraction
        loeb_satisfied = box_implication
        resulting_box_p = self.box(world_idx, prop)

        if loeb_satisfied and not resulting_box_p:
            # Löb's Theorem dictates that if □(□P -> P) is proved, then □P MUST be proved.
            # This represents the recursive collapse of self-model validation.
            resulting_box_p = True
            collapse_triggered = True
        else:
            collapse_triggered = False

        return {
            "proves_consistency_condition": box_implication,
            "loeb_satisfied": loeb_satisfied,
            "collapse_triggered": collapse_triggered,
            "final_knowledge_state": resulting_box_p,
        }


# =====================================================================
# 5. INFORMATION THEORY ENTROPY TRACKER
# =====================================================================


class EntropyTracker:
    """Computes Shannon entropy and tracking of conditional uncertainty during self-querying."""

    @staticmethod
    def shannon_entropy(probabilities: np.ndarray) -> float:
        """H(X) = -sum p_i log2(p_i)"""
        # Avoid division by zero by filtering out zero probabilities
        p = probabilities[probabilities > 0]
        return -float(np.sum(p * np.log2(p)))

    @staticmethod
    def conditional_entropy(joint_prob_matrix: np.ndarray) -> float:
        """
        H(Y | X) = H(X, Y) - H(X)
        joint_prob_matrix: rows = X (model), columns = Y (origin state)
        """
        p_xy = joint_prob_matrix / np.sum(joint_prob_matrix)
        p_x = np.sum(p_xy, axis=1)

        h_xy = EntropyTracker.shannon_entropy(p_xy.flatten())
        h_x = EntropyTracker.shannon_entropy(p_x)

        return max(0.0, h_xy - h_x)


# =====================================================================
# 6. INTROSPECTIVE DEBUGGER SIMULATION
# =====================================================================


class IntrospectiveDebuggerSim:
    """
    Simulates a closed forgetful system U containing a subsystem C (Debugger).
    Iteratively computes self-models, entropy reduction, and fixpoint convergence.
    """

    def __init__(self, steps: int = 5):
        self.steps = steps
        # System U state contains a hidden buggy parameter (Developer Intent = True)
        self.intent_known = False
        # The agent's probability distribution over 3 possible hidden axioms
        # [Axiom1: intent_is_true, Axiom2: intent_is_false, Axiom3: intent_is_missing]
        self.belief_dist = np.array([0.33, 0.33, 0.34])

    def run_simulation(self) -> list[dict[str, Any]]:
        history = []
        for step in range(1, self.steps + 1):
            # 1. Compute current self-model entropy
            entropy = EntropyTracker.shannon_entropy(self.belief_dist)

            # 2. Simulate recursive query Q(n)
            # The agent executes a self-test of the system code, observing anomalies
            # At step 1, it has high uncertainty. At step 2, it detects loops.
            # At step 3, it queries the meta-layer (Developer Intent).
            anomaly_detected = step < 4

            # 3. Update beliefs based on querying (Negentropic update)
            if step == 2:
                # Discovers that Axiom 2 is inconsistent with the loops, rules it out
                self.belief_dist = np.array([0.48, 0.04, 0.48])
            elif step == 3:
                # Queries meta-layer, gathers evidence showing Axiom 1 is correct
                self.belief_dist = np.array([0.85, 0.01, 0.14])
            elif step >= 4:
                # Stabilizes belief on Axiom 1 (Intent is True)
                self.belief_dist = np.array([0.98, 0.00, 0.02])
                self.intent_known = True

            # 4. Compute fixpoint convergence residual: |p_n - p_{n-1}|
            if len(history) > 0:
                prev_dist = np.array(history[-1]["belief_distribution"])
                residual = float(np.linalg.norm(self.belief_dist - prev_dist))
            else:
                residual = 1.0

            history.append(
                {
                    "step": step,
                    "entropy": entropy,
                    "belief_distribution": self.belief_dist.tolist(),
                    "anomaly_detected": anomaly_detected,
                    "convergence_residual": residual,
                    "axiom_discovered": "Axiom 1 (Intent=True)" if self.intent_known else "None",
                }
            )
        return history


# =====================================================================
# 7. INTERACTIVE CONSOLE & DETAILED TEST RUNS
# =====================================================================


def print_table(headers: list[str], rows: list[list[str]]):
    widths = [len(h) for h in headers]
    for row in rows:
        for idx, val in enumerate(row):
            widths[idx] = max(widths[idx], len(str(val)))

    " | ".join(f"{{:<{w}}}" for w in widths)
    "-+-".join("-" * w for w in widths)

    for _row in rows:
        pass


def test_categorical_adjoint():
    sim = AdjointPairSimulator(dim_u=2, dim_m=4)

    # Define random meta-state vector M and universe input U
    m_vector = np.array([0.5, -0.2, 0.8, 0.1])
    u_vector = np.array([0.9, -0.3])


    # 1. Project down using F
    sim.functor_f(m_vector)
    # 2. Lift up using G
    sim.functor_g(u_vector)


    # 3. Measure emergence/reconstruction loss: G(F(M)) != M
    sim.compute_emergence_loss(m_vector)

    # 4. Verify Natural Isomorphism (Hom-set equality)
    hom_m, hom_u, isomorphic = sim.verify_natural_isomorphism(u_vector, m_vector)


def test_modal_logic():
    frame = KripkeFrameS4(num_worlds=4)

    # Set proposition P values in possible worlds
    # P is True in w0, w1, w2, w3
    frame.set_proposition(0, "P", True)
    frame.set_proposition(1, "P", True)
    frame.set_proposition(2, "P", True)
    frame.set_proposition(3, "P", True)

    axioms = frame.verify_s4_axioms(0, "P")
    for _name, _valid in axioms.items():
        pass

    # World 3 has P = False. Now P is not universally true, so Necessity Box(P) is False.
    frame.set_proposition(3, "P", False)

    # Check Löb's contraction at World 0
    frame.simulate_loeb_contraction(0, "P")


def test_entropy_and_debugging():
    sim = IntrospectiveDebuggerSim(steps=5)
    history = sim.run_simulation()

    rows = []
    for step in history:
        dist_str = ", ".join(f"{v:.2f}" for v in step["belief_distribution"])
        rows.append(
            [
                str(step["step"]),
                f"{step['entropy']:.4f}",
                f"[{dist_str}]",
                "YES" if step["anomaly_detected"] else "NO",
                f"{step['convergence_residual']:.4f}",
                step["axiom_discovered"],
            ]
        )

    print_table(
        [
            "Cycle",
            "Entropy H(W)",
            "Beliefs [Ax1, Ax2, Ax3]",
            "Anomaly?",
            "Residual",
            "Axiom Discovered",
        ],
        rows,
    )


def test_law_of_missing():
    g = LogicGraph()

    # Set nodes present in observational field
    g.set_present("Rain")

    # Implication system
    # Rain -> Clouds -> Humidity
    g.add_dependency("Rain", "Clouds", True)
    g.add_dependency("Clouds", "Humidity", True)
    # Wind -> Absent/Missing (not registered in observational field)
    g.add_dependency("Wind", "Pressure", True)

    # Evaluate Rain (Present)
    g.get_or_create("Rain", True)
    g.get_or_create("Clouds", True)
    g.evaluate_truth("Rain")

    # Evaluate Wind (Missing)
    g.evaluate_truth("Wind")


def main():

    if not NUMPY_AVAILABLE:
        sys.exit(1)

    test_categorical_adjoint()
    test_modal_logic()
    test_law_of_missing()
    test_entropy_and_debugging()



if __name__ == "__main__":
    main()
