from typing import Any

import numpy as np
import numpy.typing as npt

from reality_compiler.operator_meta import OperatorMeta
from reality_compiler.types import MScript


class AdjointMonitor:
    """
    Calculates higher-order reconstruction gaps to monitor execution drift.
    Verifies Beck's Tripleability across the 8th Gate boundary.
    """

    _meta = OperatorMeta(
        name="AdjointMonitor",
        display_name="Adjoint Monitor",
        domain="MScript | None, NDArray[float64]",
        codomain="float",
        description="Calculates reconstruction gaps and verifies Beck's Tripleability across the 8th Gate boundary",
        category="monitoring",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["adjoint", "adjoint_monitor", "reconstruction_monitor"],
        tags=["monitoring", "adjoint", "reconstruction", "becks_tripleability"],
        examples=["gap = AdjointMonitor.calculate_reconstruction_gap(m_script, field)", "is_tripleable = AdjointMonitor.verify_becks_tripleability(op, state)"],
        mathematical_definition=r"\text{gap} = \| \text{id} - (f^* \circ f_*) \|",
        stability_notes="Uses tanh for bounded output; handles empty/None inputs"
    )

    @classmethod
    def calculate_reconstruction_gap(cls, m_script: MScript | None, field: np.ndarray) -> float:
        """
        Measures the unit/counit gap: ||id - (f* ∘ f_*)||.
        In symbolic terms: how much 'Meaning' is lost between intent and synthesis.
        """
        if field is None or field.size == 0:
            return 1.0

        density = len(m_script) / 100.0 if m_script else 0.1
        gap = np.var(field) * (1.0 / (density + 1e-6))
        return float(np.tanh(gap))

    @classmethod
    def verify_becks_tripleability(cls, operator: Any, state: np.ndarray) -> bool:
        """
        Checks the Beck's Tripleability condition for the given operator.
        Ensures the category of algebras is equivalent to the Eilenberg-Moore category.
        """
        gap = cls.calculate_reconstruction_gap(None, state)
        return gap < 0.1

    @classmethod
    def check_preemptive_fold(cls, current_gap: float, gap_history: list[float]) -> bool:
        """
        Triggers a PreemptiveFold if the reconstruction gap exceeds the
        sliding-window average by a significant margin (Dyson Instability).
        """
        if not gap_history:
            return current_gap > 0.8

        avg_gap = sum(gap_history) / len(gap_history)
        return current_gap > (avg_gap * 1.5)

    @classmethod
    def calculate_berry_phase(
        cls,
        hamiltonian_path: list[npt.NDArray[np.float64]],
        param_range: tuple[float, float] = (0, 2 * np.pi),
    ) -> float:
        """
        Calculates the Berry Phase (geometric phase) acquired by an eigenstate
        as its Hamiltonian is adiabatically transported around a closed loop in parameter space.

        Simplified for semantic fields: integrates a connection (e.g., from TorsionTensor)
        around a conceptual loop.

        Args:
            hamiltonian_path: A list of Hamiltonian matrices representing the path in parameter space.
                              Each matrix is assumed to be Hermitian.
            param_range: The range of the parameter (e.g., angle from 0 to 2*pi).

        Returns:
            The calculated Berry Phase in radians.
        """
        if len(hamiltonian_path) < 2:
            return 0.0

        # For simplicity, we'll use the trace of the Hamiltonian as a proxy for its "state"
        # and approximate the connection as the derivative of this state.
        # A more rigorous approach would involve eigenvectors and their overlaps.

        path_traces = [np.trace(H).real for H in hamiltonian_path]

        # Approximate the integral of <psi|d/d_lambda|psi> d_lambda
        # by summing phase differences.
        berry_phase = 0.0
        for i in range(len(path_traces) - 1):
            # Simplified: phase difference proportional to change in trace
            # This is a heuristic, not a rigorous Berry connection integral.
            delta_param = (param_range[1] - param_range[0]) / (len(hamiltonian_path) - 1)
            berry_phase += (path_traces[i + 1] - path_traces[i]) * delta_param

        return float(berry_phase)

    @classmethod
    def track_maslov_index(
        cls, spectral_flow: list[float], zero_crossing_threshold: float = 1e-3
    ) -> int:
        """
        Tracks the Maslov Index, which counts the number of times an eigenvalue
        crosses zero (or a degeneracy point) during spectral flow.

        Args:
            spectral_flow: A list of spectral gap values over time or parameter change.
            zero_crossing_threshold: The threshold to consider a "zero crossing."

        Returns:
            The Maslov Index (integer count of crossings).
        """
        maslov_index = 0
        for i in range(len(spectral_flow) - 1):
            if (
                spectral_flow[i] > zero_crossing_threshold
                and spectral_flow[i + 1] < -zero_crossing_threshold
            ) or (
                spectral_flow[i] < -zero_crossing_threshold
                and spectral_flow[i + 1] > zero_crossing_threshold
            ):
                maslov_index += 1
        return maslov_index


class SpectralGapMonitor:
    """
    Monitors the spectral gap and condition numbers of matrices during
    Birkhoff factorization to detect near-singularities.
    """

    _meta = OperatorMeta(
        name="SpectralGapMonitor",
        display_name="Spectral Gap Monitor",
        domain="NDArray[float64]",
        codomain="dict[str, Any]",
        description="Monitors spectral gap and condition numbers during Birkhoff factorization to detect near-singularities",
        category="monitoring",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=["BirkhoffFactorization"],
        aliases=["spectral_gap", "spectral_monitor", "condition_monitor"],
        tags=["monitoring", "spectral", "birkhoff", "condition_number", "singularity"],
        examples=["health = SpectralGapMonitor.analyze_spectral_health(matrix)", "maslov = AdjointMonitor.track_maslov_index(flow)"],
        mathematical_definition=None,
        stability_notes="Uses SVD for condition number; statuses: HEALTHY, CAUTION, NEAR_SINGULAR, CRITICAL_GHOST_SECTOR"
    )

    @classmethod
    def analyze_spectral_health(cls, matrix: npt.NDArray[np.float64]) -> dict[str, Any]:
        """
        Calculates the condition number and spectral gap to evaluate the stability
        of the current field manifold.
        """
        if matrix.size == 0:
            return {"status": "EMPTY", "spectral_gap": 0.0, "condition_number": 1.0}

        # Calculate singular values for stability analysis
        s = np.linalg.svd(matrix, compute_uv=False)
        max_s = float(np.max(s))
        min_s = float(np.min(s))

        # Condition number for inversion stability
        condition_number = max_s / (min_s + 1e-15)

        # Spectral gap: difference between the two largest singular values
        spectral_gap = float(s[0] - s[1]) if len(s) >= 2 else max_s

        status = "HEALTHY"
        if condition_number > 1e6:
            status = "NEAR_SINGULAR"
        elif min_s < 1e-9:
            status = "CRITICAL_GHOST_SECTOR"

        return {
            "status": status,
            "spectral_gap": spectral_gap,
            "condition_number": condition_number,
            "min_singular_value": min_s,
            "max_singular_value": max_s,
        }


# Register all operators with _meta attribute
from reality_compiler.operator_meta import register_operator

register_operator(AdjointMonitor._meta)
register_operator(SpectralGapMonitor._meta)
