"""
Spectral Ghost Discovery - active discovery engine for high-torsion manifolds.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from uuid import uuid4

import numpy as np
from numpy.typing import NDArray

from reality_compiler.memory.ghost_trace import GhostTraceManager
from reality_compiler.types import TorsionTensor


@dataclass(frozen=True)
class GhostTrace:
    """Serializable spectral ghost trace."""

    trace_id: str
    eigenvalue: float
    coordinate: str
    weight: float
    resonance_score: float


class SpectralGhostDiscovery:
    """
    Active spectral ghost discovery.

    Converts passive GhostTrace storage into an active detector over the near-null
    spectrum of torsion tensors. Ghost modes are projected into the memory lattice
    as navigational beacons for future re-seeding.
    """

    def __init__(
        self,
        ghost_trace_manager: GhostTraceManager | None = None,
        threshold: float = 1e-3,
    ) -> None:
        self.ghost_trace_manager = ghost_trace_manager or GhostTraceManager()
        self.threshold = threshold

    def discover_ghosts(
        self,
        torsion_tensor: TorsionTensor,
        memory_lattice: Any | None = None,
    ) -> list[dict[str, Any]]:
        """
        Discover ghost modes in a torsion tensor.

        Args:
            torsion_tensor: Tensor to spectrally decompose.
            memory_lattice: Optional memory lattice for anchoring ghost modes.

        Returns:
            List of ghost trace dictionaries.
        """
        eigenvals, eigenvecs = self._spectral_decomposition(torsion_tensor.matrix)
        ghost_mask = np.abs(eigenvals) < self.threshold
        traces: list[dict[str, Any]] = []

        for idx in np.where(ghost_mask)[0]:
            mode = eigenvecs[:, idx]
            trace_id = f"GHOST-{uuid4().hex[:6]}"
            weight = float(np.linalg.norm(mode))
            resonance_score = self._resonance_score(trace_id, mode)
            trace = GhostTrace(
                trace_id=trace_id,
                eigenvalue=float(eigenvals[idx]),
                coordinate=f"GHOST-{uuid4().hex[:6]}",
                weight=weight,
                resonance_score=resonance_score,
            )
            traces.append(self._to_dict(trace))

            if memory_lattice is not None:
                memory_lattice.anchor(
                    label="SPECTRAL_GHOST",
                    why=f"Ghost mode λ={trace.eigenvalue:.2e}",
                    weight=weight,
                    coordinate=trace.coordinate,
                    torsion_residue=mode,
                )

        return traces

    def _spectral_decomposition(
        self, matrix: NDArray[np.float64]
    ) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
        """Return eigenvalues and eigenvectors for a torsion matrix."""
        arr = np.asarray(matrix, dtype=np.float64)
        if arr.size == 0 or arr.ndim < 2:
            return np.array([], dtype=np.float64), np.zeros((0, 0), dtype=np.float64)
        return np.linalg.eigh(arr if np.allclose(arr, arr.T) else (arr + arr.T) / 2.0)

    def _resonance_score(self, trace_id: str, mode: NDArray[np.float64]) -> float:
        """Estimate resonance against stored ghost traces."""
        stored = self.ghost_trace_manager.ghost_traces
        if not stored:
            return 0.0
        return float(
            np.mean([1.0 / (1.0 + abs(item.get("lacunon_charge", 0.0))) for item in stored])
        )

    @staticmethod
    def _to_dict(trace: GhostTrace) -> dict[str, Any]:
        return {
            "trace_id": trace.trace_id,
            "eigenvalue": trace.eigenvalue,
            "coordinate": trace.coordinate,
            "weight": trace.weight,
            "resonance_score": trace.resonance_score,
        }
