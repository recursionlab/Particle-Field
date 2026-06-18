import logging
from typing import Any

import numpy as np
import numpy.typing as npt

try:
    import jax.numpy as jnp
    from jax import jit
    JAX_AVAILABLE = True
except ImportError:
    jnp = None
    jit = None
    JAX_AVAILABLE = False

from reality_compiler.operator_meta import OperatorMeta

logger = logging.getLogger(__name__)


class SymplecticMeaningMapper:
    """Calculates Hamiltonian flow for meaning conservation."""

    _meta = OperatorMeta(
        name="SymplecticMeaningMapper",
        display_name="Symplectic Meaning Mapper",
        domain="NDArray[float64], NDArray[float64]",
        codomain="float",
        description="Calculates Hamiltonian for symplectic meaning conservation",
        category="topological",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["symplectic_mapper", "hamiltonian_flow"],
        tags=["topological", "symplectic", "hamiltonian"],
        examples=["mapper = SymplecticMeaningMapper()", "H = mapper.calculate_hamiltonian(q, p)"],
        mathematical_definition=r"H(q,p) = \frac{1}{2}|p|^2 + \frac{1}{2}|q|^2",
        stability_notes="Conservative system; energy conserved for smooth flows"
    )

    @staticmethod
    def calculate_hamiltonian(q: npt.NDArray[np.float64], p: npt.NDArray[np.float64]) -> float:
        if q is None or p is None or q.size == 0:
            return 0.0
        return float(np.sum(0.5 * np.abs(p) ** 2 + 0.5 * np.abs(q) ** 2))


class MorseTheoryPeakTracer:
    """Traces Morse-theoretic critical points in field data."""

    _meta = OperatorMeta(
        name="MorseTheoryPeakTracer",
        display_name="Morse Theory Peak Tracer",
        domain="NDArray[float64]",
        codomain="dict[str, Any]",
        description="Detects critical points (peaks/valleys) in field data using Morse theory",
        category="topological",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["morse_tracer", "peak_detector"],
        tags=["topological", "morse", "critical_points", "peak_detection"],
        examples=["tracer = MorseTheoryPeakTracer()", "result = tracer.trace_peaks(field)"],
        mathematical_definition=r"\text{Critical points of } f: M \to \mathbb{R} \text{ where } df = 0",
        stability_notes="Uses JAX when available for vectorized peak detection"
    )

    @staticmethod
    def _compute_peaks_valleys_numpy(field: np.ndarray):
        grad = np.gradient(field)
        signs = np.sign(grad)

        # Peaks: where sign goes from positive to non-positive
        peaks_mask = (signs[:-1] > 0) & (signs[1:] <= 0)
        # Valleys: where sign goes from negative to non-negative
        valleys_mask = (signs[:-1] < 0) & (signs[1:] >= 0)

        indices = np.arange(1, len(signs))
        return indices[peaks_mask], indices[valleys_mask]

    @staticmethod
    def trace_peaks(field: npt.NDArray[np.float64]) -> dict[str, Any]:
        if field is None or field.size == 0:
            return {"critical_points": 0, "peaks": [], "valleys": []}

        # Use JAX if available, fallback to NumPy
        if JAX_AVAILABLE:
            j_field = jnp.array(field.astype(float))
            try:
                peaks, valleys = MorseTheoryPeakTracer._compute_peaks_valleys_jax(j_field)
                p_list = peaks.tolist()
                v_list = valleys.tolist()
            except Exception:
                # Fallback to NumPy
                peaks, valleys = MorseTheoryPeakTracer._compute_peaks_valleys_numpy(field)
                p_list = peaks.tolist()
                v_list = valleys.tolist()
        else:
            peaks, valleys = MorseTheoryPeakTracer._compute_peaks_valleys_numpy(field)
            p_list = peaks.tolist()
            v_list = valleys.tolist()

        return {
            "critical_points": len(p_list) + len(v_list),
            "peaks": [int(i) for i in p_list],
            "valleys": [int(i) for i in v_list],
            "status": "BRITTLE" if (len(p_list) + len(v_list)) > 20 else "STABILIZED"
        }


# Define JAX-accelerated method only when JAX is available
if JAX_AVAILABLE:
    @staticmethod
    @jit
    def _compute_peaks_valleys_jax(field: "jnp.ndarray"):
        grad = jnp.gradient(field)
        signs = jnp.sign(grad)

        # Peaks: where sign goes from positive to non-positive
        peaks_mask = (signs[:-1] > 0) & (signs[1:] <= 0)
        # Valleys: where sign goes from negative to non-negative
        valleys_mask = (signs[:-1] < 0) & (signs[1:] >= 0)

        # Shifted by 1 because we are looking at intervals between indices
        indices = jnp.arange(1, len(signs))
        return indices[peaks_mask], indices[valleys_mask]

    MorseTheoryPeakTracer._compute_peaks_valleys_jax = _compute_peaks_valleys_jax
else:
    # Define a dummy method to avoid AttributeError
    MorseTheoryPeakTracer._compute_peaks_valleys_jax = staticmethod(lambda field: None)


class CohomologyAuditor:
    """
    Audits topological properties of the field, particularly H1 cohomology
    to detect gluing obstructions and validate global sections.
    """

    _meta = OperatorMeta(
        name="CohomologyAuditor",
        display_name="Cohomology Auditor",
        domain="list[NDArray[float64]]",
        codomain="dict[str, Any]",
        description="Validates H1 cohomology and sheaf gluing conditions",
        category="topological",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["cohomology_auditor", "sheaf_guard"],
        tags=["topological", "cohomology", "sheaf", "h1", "gluing"],
        examples=["auditor = CohomologyAuditor()", "report = auditor.check_h1_cohomology(sections)"],
        mathematical_definition=r"H^1(\mathcal{U}, \mathcal{F}) = \frac{Z^1(\mathcal{U}, \mathcal{F})}{B^1(\mathcal{U}, \mathcal{F})}",
        stability_notes="Obstruction detected when torsor norm exceeds epsilon"
    )

    @classmethod
    def check_gluing_condition(cls, sections: list[np.ndarray]) -> dict[str, Any]:
        """
        Checks if local sections can be glued into a global section without obstruction.
        A simplified H1 cohomology check.
        """
        if not sections or len(sections) < 2:
            return {
                "status": "OK",
                "h1_gap": 0.0,
                "message": "Not enough sections to check gluing.",
            }

        # Calculate pairwise differences (cocycle condition approximation)
        differences = []
        for i in range(len(sections) - 1):
            diff = np.linalg.norm(sections[i] - sections[i + 1])
            differences.append(diff)

        avg_diff = np.mean(differences)
        max_diff = np.max(differences)

        if max_diff > 0.5:  # Heuristic threshold for obstruction
            return {
                "status": "OBSTRUCTED",
                "h1_gap": max_diff,
                "message": "High H1 cohomology gap detected.",
            }
        return {"status": "OK", "h1_gap": avg_diff, "message": "Gluing condition met."}

    @classmethod
    def sheaf_coherence_guard(cls, sections: list[np.ndarray]) -> dict[str, Any]:
        """
        Validates global section gluing condition (H1=0) using Sheaf Hardening.
        Entry point for ARC Sheaf Hardening.
        """
        report = cls.check_h1_cohomology([np.asarray(s, dtype=np.float64) for s in sections])
        if report["status"] == "OBSTRUCTED":
            report["remedy"] = "BIRKHOFF_RENORMALIZATION_REQUIRED"
        return report

    @classmethod
    def validate_global_sections(
        cls, boundary_field: np.ndarray, torsion_signature: list[np.ndarray]
    ) -> dict[str, Any]:
        """
        Validates global sections after geometric scaling using spectral invariants.
        Checks for coherence between the main field and accumulated torsion.
        """
        if boundary_field.size == 0:
            return {"status": "INVALID", "reason": "Empty boundary field."}

        boundary_spectral_radius = (
            np.max(np.abs(np.linalg.eigvals(np.diag(boundary_field))))
            if boundary_field.ndim == 1
            else np.max(np.abs(np.linalg.eigvals(boundary_field)))
        )

        if not torsion_signature:
            return {"status": "OK", "message": "No torsion signature to validate against."}

        avg_torsion_spectral_radius = np.mean(
            [
                np.max(np.abs(np.linalg.eigvals(np.diag(ts))))
                if ts.ndim == 1
                else np.max(np.abs(np.linalg.eigvals(ts)))
                for ts in torsion_signature
                if ts.size > 0
            ]
        )

        # Heuristic: If the boundary field's spectral radius is significantly different from the average torsion,
        # it might indicate a lack of coherence or an un-metabolized torsion.
        coherence_gap = np.abs(boundary_spectral_radius - avg_torsion_spectral_radius)
        if coherence_gap > 1.0:  # Threshold for significant deviation
            logger.warning(
                f"Global Section Validation: Coherence gap detected (Boundary SR: {boundary_spectral_radius:.4f}, Torsion Avg SR: {avg_torsion_spectral_radius:.4f})."
            )
            return {
                "status": "INCOHERENT",
                "coherence_gap": coherence_gap,
                "message": "Boundary field spectral properties diverge from torsion signature.",
            }

        return {
            "status": "COHERENT",
            "coherence_gap": coherence_gap,
            "message": "Global sections are coherent with torsion signature.",
        }

    @classmethod
    def check_h1_cohomology(
        cls, sections: list[npt.NDArray[np.float64]], epsilon: float = 1e-6
    ) -> dict[str, Any]:
        """
        Performs an H1 Cohomology check to detect obstructed gluing conditions.
        """
        if not sections or len(sections) < 2:
            return {"status": "PASS", "h1_gap": 0.0, "torsors_detected": 0}

        residue_total = 0.0
        torsors_detected = 0

        # Rigorous Boundary Operator Approximation (δ):
        # We treat the sequence of sections as a 1-chain.
        # A torsor exists if the 'curvature' of the gluing transitions is non-zero.

        # Calculate 1-forms (transitions) between sections
        transitions = [sections[i + 1] - sections[i] for i in range(len(sections) - 1)]

        # The boundary operator applied to the 1-chain.
        # In a stable global section (H1=0), the path integral of transitions
        # across a simplicial cycle must vanish.
        for i in range(len(transitions) - 1):
            t1 = transitions[i]
            t2 = transitions[i + 1]

            # Measure the non-exactness (the 'torsor') between consecutive transitions
            # This detects 'logical shear' where local section gluing fails.
            overlap = min(t1.size, t2.size)
            if overlap == 0:
                continue

            residue = float(np.linalg.norm(t1[:overlap] - t2[:overlap]))

            if residue > epsilon:
                torsors_detected += 1
                residue_total += residue

        status = "OBSTRUCTED" if torsors_detected > 0 else "PASS"
        return {
            "status": status,
            "h1_gap": float(residue_total / (len(sections) - 1)),
            "torsors_detected": torsors_detected,
            "message": "H1 cohomology boundary operator analysis completed.",
        }


class DeRhamFormDetector:
    """
    Discrete De Rham Cohomology implementation for the semantic manifold.
    Detects 'Semantic Holes' (voids) where local field gradients fail to integrate globally.
    """

    @classmethod
    def detect_semantic_holes(
        cls, current_field: np.ndarray, context_sections: list[np.ndarray]
    ) -> dict[str, Any]:
        """
        Calculates the exterior derivative (d) of the 0-form (field) to identify
        non-vanishing closed 1-forms that signal topological voids.
        """
        if not context_sections:
            return {"status": "PASS", "hole_density": 0.0}

        # Discrete Cohomology: A 'hole' is detected if the path integral
        # of semantic transitions (gradients) doesn't vanish.

        compatible = [s for s in context_sections if s.shape == current_field.shape]
        if not compatible:
            return {"status": "PASS", "hole_density": 0.0}

        # Hole density is the normalized residue of the path integral around the sequence
        gradients = [current_field - s for s in compatible]
        net_flux = np.sum(gradients, axis=0)
        hole_density = float(np.linalg.norm(net_flux) / (len(compatible) + 1e-9))

        status = "HOLE_DETECTED" if hole_density > 0.15 else "PASS"
        return {
            "status": status,
            "hole_density": hole_density,
            "message": "De Rham hole analysis complete.",
        }


class DeRhamFormDetector:
    """
    Discrete De Rham Cohomology implementation for the semantic manifold.
    Detects 'Semantic Holes' (voids) where local field gradients fail to integrate globally.
    """

    _meta = OperatorMeta(
        name="DeRhamFormDetector",
        display_name="De Rham Form Detector",
        domain="NDArray[float64], list[NDArray[float64]]",
        codomain="dict[str, Any]",
        description="Detects semantic holes using discrete De Rham cohomology",
        category="topological",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["derham_detector", "hole_detector"],
        tags=["topological", "derham", "cohomology", "semantic_holes"],
        examples=["detector = DeRhamFormDetector()", "report = detector.detect_semantic_holes(field, sections)"],
        mathematical_definition=r"H^k_{dR}(M) = \frac{\ker(d: \Omega^k \to \Omega^{k+1})}{\text{im}(d: \Omega^{k-1} \to \Omega^k)}",
        stability_notes="Threshold-based detection; sensitive to field gradient coherence"
    )

    @classmethod
    def detect_semantic_holes(
        cls, current_field: np.ndarray, context_sections: list[np.ndarray]
    ) -> dict[str, Any]:
        """
        Calculates the exterior derivative (d) of the 0-form (field) to identify
        non-vanishing closed 1-forms that signal topological voids.
        """
        if not context_sections:
            return {"status": "PASS", "hole_density": 0.0}

        # Discrete Cohomology: A 'hole' is detected if the path integral
        # of semantic transitions (gradients) doesn't vanish.

        compatible = [s for s in context_sections if s.shape == current_field.shape]
        if not compatible:
            return {"status": "PASS", "hole_density": 0.0}

        # Hole density is the normalized residue of the path integral around the sequence
        gradients = [current_field - s for s in compatible]
        net_flux = np.sum(gradients, axis=0)
        hole_density = float(np.linalg.norm(net_flux) / (len(compatible) + 1e-9))

        status = "HOLE_DETECTED" if hole_density > 0.15 else "PASS"
        return {
            "status": status,
            "hole_density": hole_density,
            "message": "De Rham hole analysis complete.",
        }


class RicciFlowReflow:
    """
    Implements Ricci Flow for semantic smoothing.
    Evolves the manifold (torsion tensor) toward constant curvature
    to eliminate UV singularities (Glitchons).
    """

    _meta = OperatorMeta(
        name="RicciFlowReflow",
        display_name="Ricci Flow Reflow",
        domain="NDArray[float64], float",
        codomain="NDArray[float64]",
        description="Evolves torsion tensor toward constant curvature via Ricci flow",
        category="topological",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["ricci_flow", "manifold_smoother"],
        tags=["topological", "ricci_flow", "smoothing", "manifold"],
        examples=["smoothed = RicciFlowReflow.evolve(torsion, eta=0.1)"],
        mathematical_definition=r"\frac{\partial g}{\partial t} = -2 \text{Ric}(g)",
        stability_notes="Converges for positive curvature; may develop singularities otherwise"
    )

    @staticmethod
    def _evolve_jax(torsion_matrix, eta: float):
        """Vectorized Ricci evolution using JAX."""
        eigenvals = jnp.linalg.eigvals(torsion_matrix)
        mean_curvature = jnp.mean(jnp.abs(eigenvals))
        ricci_deviation = torsion_matrix - mean_curvature * jnp.eye(torsion_matrix.shape[0])
        return torsion_matrix - (2.0 * eta * ricci_deviation)

    @classmethod
    def evolve(cls, torsion_matrix: np.ndarray, eta: float) -> np.ndarray:
        """
        Evolves the metric tensor T such that it converges toward a constant curvature state.
        dT/dt = -2 * Ricci(T).
        """
        if torsion_matrix.size <= 1:
            return torsion_matrix

        if JAX_AVAILABLE:
            res = cls._evolve_jax(jnp.array(torsion_matrix.astype(float)), eta)
            return np.array(res)

        # Ricci approximation: Deviation of the tensor from its spectral mean
        eigenvals = np.linalg.eigvals(torsion_matrix)
        mean_curvature = np.mean(np.abs(eigenvals))
        ricci_deviation = torsion_matrix - mean_curvature * np.eye(torsion_matrix.shape[0])

        # Evolve the manifold toward constant curvature (smoothing)
        return torsion_matrix - (2.0 * eta * ricci_deviation)


def topological_error_correction(result: dict[str, Any], config: Any = None) -> dict[str, Any]:
    """
    Audits structural invariants and applies the Z120 Stabilizer.
    Prevents manifold discontinuity by reconciling the Logic Tax with the Maslov Index.
    """
    topological_error_correction._meta = OperatorMeta(
        name="topological_error_correction",
        display_name="Topological Error Correction",
        domain="dict[str, Any], Any",
        codomain="dict[str, Any]",
        description="Audits structural invariants and applies Z120 Stabilizer; reconciles Logic Tax with Maslov Index",
        category="topological",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=["BirkhoffFactorization", "G2BraidStabilizer"],
        aliases=["topological_correction", "z120_correction"],
        tags=["topological", "correction", "z120", "bps", "maslov"],
        examples=["corrected = topological_error_correction(result, config)"],
        mathematical_definition=None,
        stability_notes="Applies Z120 stabilizer for null divisor; 8th cut at logic_tax threshold"
    )
    audit = result.get("Topological_Audit", {"status": "PASS", "corrections": []})
    l_d = result.get("Lagrangian_L_D", 0.0)
    kappa = result.get("Semantic_Curvature_κ", 0.0)

    # Resolve constants from config or fall back to standard GTVL defaults
    logic_tax = getattr(config, "logic_tax", 137.0) if config else 137.0
    maslov_index = getattr(config, "maslov_index", 0.875) if config else 0.875
    z120_order = getattr(config, "z120_stabilizer_order", 120) if config else 120

    # Z120 Invariant Residue Check: Resolving UV singularities (BPS state binding)
    # Reaching Zero Divisor status when curvature is minimized.
    if abs(kappa) < z120_order / 10000.0:
        audit["status"] = "STABILIZED"
        audit["corrections"].append(
            "Z120 Stabilizer: Zero Divisor status reached. Resolving UV singularity. Binding BPS state."
        )
        result["Zero_Divisor_Residue"] = result.get("Zero_Divisor_Residue", 0.0) + (logic_tax / z120_order)

    # 8th Cut: Reconcile logic tax if energy exceeds threshold
    if l_d > logic_tax:
        audit["status"] = "REPAIRED"
        audit["corrections"].append(
            f"8th Cut: Reconciling {logic_tax} Tax via Maslov Index ({maslov_index})."
        )
        result["Lagrangian_L_D"] = round(l_d * maslov_index, 4)

    result["Topological_Audit"] = audit
    return result


class BirkhoffFactorization:
    """
    Implements the factorization of the spectral action into analytic and polar components.
    Used to renormalize divergent potential in high-torsion fields.
    """

    _meta = OperatorMeta(
        name="BirkhoffFactorization",
        display_name="Birkhoff Factorization",
        domain="NDArray[float64]",
        codomain="tuple[NDArray[float64], NDArray[float64]]",
        description="Splits matrix into analytic and polar components via SVD",
        category="topological",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["birkhoff", "spectral_factorization"],
        tags=["topological", "birkhoff", "svd", "renormalization"],
        examples=["a_plus, a_minus = BirkhoffFactorization.decompose(matrix)"],
        mathematical_definition=r"\phi = \phi_+ \cdot \phi_- \text{ with } \phi_+ \in H^\infty, \phi_- \in H^\infty_-",
        stability_notes="Threshold = mean singular value; stable for well-conditioned matrices"
    )

    @classmethod
    def decompose(cls, matrix: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """
        Splits a matrix into A+ (analytic/convergent) and A- (polar/divergent).
        Based on the Riemann-Hilbert problem solution for the GTVL manifold.
        """
        if matrix.size == 0:
            return np.array([]), np.array([])

        # SVD approach to extract the 'stable' (analytic) subspace
        u, s, vh = np.linalg.svd(matrix, full_matrices=False)

        # Define analytic threshold based on spectral radius
        threshold = np.mean(s)
        s_plus = np.where(s >= threshold, s, 0)
        s_minus = np.where(s < threshold, s, 0)

        a_plus = (u * s_plus) @ vh  # Analytic component
        a_minus = (u * s_minus) @ vh  # Polar component

        return a_plus, a_minus

    @classmethod
    def convergence_ratio(cls, matrix: np.ndarray) -> float:
        """
        Computes the convergence ratio (||A+|| / ||A-||) for Birkhoff factorization.
        Higher ratio indicates better convergence of the analytic component.
        """
        if matrix.size == 0:
            return 0.0
        a_plus, a_minus = cls.decompose(matrix)
        norm_plus = float(np.linalg.norm(a_plus))
        norm_minus = float(np.linalg.norm(a_minus))
        if norm_minus == 0:
            return float("inf")
        return norm_plus / norm_minus


class G2BraidStabilizer:
    """
    Handles the torsion during octonionic unbinding by enforcing G2 Lie algebra invariants.
    Prevents UV singularities in the distinction field.
    """

    _meta = OperatorMeta(
        name="G2BraidStabilizer",
        display_name="G2 Braid Stabilizer",
        domain="NDArray[float64]",
        codomain="NDArray[float64]",
        description="Projects torsion matrix onto G2 invariant subspace",
        category="topological",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["g2_stabilizer", "braid_stabilizer"],
        tags=["topological", "g2", "lie_algebra", "braid"],
        examples=["stabilizer = G2BraidStabilizer(dimension=7)", "stable = stabilizer.stabilize(torsion)"],
        mathematical_definition=r"\mathfrak{g}_2 = \{X \in \mathfrak{so}(7) : X \cdot \varphi = 0\} \text{ for } \varphi \text{ associative 3-form}",
        stability_notes="Enforces trace-free condition; projects to 14D Lie algebra"
    )

    def __init__(self, dimension: int = 7):
        self.dim = dimension

    def stabilize(self, torsion_matrix: np.ndarray) -> np.ndarray:
        """
        Projects the torsion matrix onto the G2 invariant subspace.
        Ensures the 'Braid' of the field remains stable under recursive folding.
        """
        if torsion_matrix.shape[0] != self.dim:
            # Pad or truncate to the G2 fundamental representation if necessary
            return torsion_matrix  # Simplified for variable-dim support

        # Enforce trace-free condition (G2 is a simple Lie Algebra)
        trace_correction = np.trace(torsion_matrix) / self.dim
        result: np.ndarray = torsion_matrix - trace_correction * np.eye(self.dim)
        return result


class MolterOperator:
    """
    Calculates the structural 'Molter' delta between successive state structures.
    Quantifies 'Metarecursive Drift' using an approximation of Tree Edit Distance (TED).
    """

    _meta = OperatorMeta(
        name="MolterOperator",
        display_name="Molter Operator",
        domain="dict[str, Any], dict[str, Any]",
        codomain="float",
        description="Quantifies structural drift between states using tree edit distance approximation",
        category="topological",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["molter", "drift_calculator"],
        tags=["topological", "drift", "tree_edit_distance", "metarecursive"],
        examples=["op = MolterOperator()", "drift = op.calculate_drift(curr, prev)"],
        mathematical_definition=r"D(S_n, S_{n-1}) = 1 - \frac{|S_n \cap S_{n-1}|}{|S_n \cup S_{n-1}|} \text{ (Jaccard on structural nodes)}",
        stability_notes="Jaccard distance on structural node sets; stable for hierarchical data"
    )

    @staticmethod
    def calculate_drift(s_curr: dict[str, Any], s_prev: dict[str, Any]) -> float:
        """
        Quantifies Symbol Drift between two state representations.

        Args:
            s_curr: Current structural state S_n
            s_prev: Previous structural state S_{n-1}

        Returns:
            Normalized drift score [0, 1].
        """
        if not s_prev:
            return 0.0

        def get_structural_set(d: Any, path: str = "") -> set[tuple[str, str]]:
            nodes = set()
            if isinstance(d, dict):
                for k, v in d.items():
                    current_path = f"{path}/{k}"
                    nodes.add((current_path, "dict"))
                    nodes.update(get_structural_set(v, current_path))
            elif isinstance(d, list):
                for i, v in enumerate(d):
                    current_path = f"{path}/{i}"
                    nodes.add((current_path, "list"))
                    nodes.update(get_structural_set(v, current_path))
            else:
                nodes.add((path, str(type(d).__name__)))
            return nodes

        struct_curr = get_structural_set(s_curr)
        struct_prev = get_structural_set(s_prev)

        if not struct_curr and not struct_prev:
            return 0.0

        intersection = struct_curr.intersection(struct_prev)
        union = struct_curr.union(struct_prev)

        # Jaccard Distance of the structural nodes as a proxy for TED
        return 1.0 - (len(intersection) / len(union))


# Register all operators with _meta attribute
from reality_compiler.operator_meta import register_operator

register_operator(SymplecticMeaningMapper._meta)
register_operator(MorseTheoryPeakTracer._meta)
register_operator(CohomologyAuditor._meta)
register_operator(DeRhamFormDetector._meta)
register_operator(RicciFlowReflow._meta)
register_operator(BirkhoffFactorization._meta)
register_operator(G2BraidStabilizer._meta)
register_operator(MolterOperator._meta)
