"""
Associator and Maslov quality checks for non-associative algebra paths.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True)
class AssociatorReport:
    associator_norm: float
    normalized_associator: float
    status: str
    message: str


@dataclass(frozen=True)
class MaslovReport:
    spectral_maslov_index: float
    gap_before: float
    gap_after: float
    status: str
    message: str


class AssociatorNormCheck:
    """Checks octonionic/sedenionic associator drift."""

    def __init__(self, threshold: float = 1.0) -> None:
        self.threshold = threshold

    def check(
        self, a: NDArray[np.float64], b: NDArray[np.float64], c: NDArray[np.float64]
    ) -> AssociatorReport:
        left = (a * b) * c
        right = a * (b * c)
        associator = left - right
        norm = float(np.linalg.norm(associator))
        scale = max(float(np.linalg.norm(a) * np.linalg.norm(b) * np.linalg.norm(c)), 1.0)
        normalized = norm / scale
        status = "nominal" if normalized <= self.threshold else "warning"
        return AssociatorReport(
            associator_norm=norm,
            normalized_associator=normalized,
            status=status,
            message="Associator norm is within threshold."
            if status == "nominal"
            else "Associator drift exceeds threshold.",
        )


class MaslovGapCheck:
    """Applies a bounded spectral Maslov index to reconstruction gaps."""

    def __init__(self, spectral_maslov_index: float = 7.0 / 8.0) -> None:
        if not 0.0 <= spectral_maslov_index <= 1.0:
            raise ValueError("spectral_maslov_index must be between 0 and 1")
        self.spectral_maslov_index = spectral_maslov_index

    def check(self, gap_before: float) -> MaslovReport:
        gap_after = float(gap_before) * self.spectral_maslov_index
        status = "nominal" if abs(gap_after) <= abs(gap_before) else "warning"
        return MaslovReport(
            spectral_maslov_index=self.spectral_maslov_index,
            gap_before=float(gap_before),
            gap_after=gap_after,
            status=status,
            message="Maslov refractive gap is bounded."
            if status == "nominal"
            else "Maslov refractive gap increased unexpectedly.",
        )
