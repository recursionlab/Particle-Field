"""
Bianchi defect monitor for torsion consistency.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True)
class BianchiDefectReport:
    defect_norm: float
    normalized_defect: float
    status: str
    message: str


class BianchiDefectMonitor:
    """Approximate Bianchi identity monitor for semantic torsion fields."""

    def __init__(self, threshold: float = 1e-6) -> None:
        self.threshold = threshold

    def check(self, torsion: NDArray[np.float64]) -> BianchiDefectReport:
        """Check whether torsion is approximately symmetric, indicating low defect."""
        arr = np.asarray(torsion, dtype=np.float64)
        defect = np.array([np.linalg.norm(arr)]) if arr.ndim != 2 else arr - arr.T
        norm = float(np.linalg.norm(defect))
        scale = max(float(np.linalg.norm(arr)), 1.0)
        normalized = norm / scale
        status = "nominal" if normalized <= self.threshold else "warning"
        return BianchiDefectReport(
            defect_norm=norm,
            normalized_defect=normalized,
            status=status,
            message="Bianchi torsion defect is within threshold."
            if status == "nominal"
            else "Bianchi torsion defect exceeds threshold.",
        )
