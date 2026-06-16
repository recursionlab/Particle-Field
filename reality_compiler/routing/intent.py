"""
Geometric Intent Router for multiversal partitions.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import cast

import numpy as np
from numpy.typing import NDArray

from reality_compiler.types import RealityAxis


@dataclass(frozen=True)
class LatentPartition:
    """A geometrically partitioned latent manifold."""

    name: str
    centroid: NDArray[np.float64]
    covariance: NDArray[np.float64]


@dataclass(frozen=True)
class RoutingDecision:
    """Intent routing result."""

    target: str
    distance: float
    requires_tunnel: bool
    tunnel_energy: float
    alignment_scores: dict[str, float]


class WassersteinMetric:
    """Lightweight Wasserstein-like distance proxy for Gaussian partitions."""

    @staticmethod
    def distance(
        point: NDArray[np.float64],
        partition: LatentPartition,
    ) -> float:
        """Compute a Mahalanobis/Wasserstein proxy distance."""
        diff = point - partition.centroid
        cov = partition.covariance + np.eye(point.size) * 1e-9
        try:
            inv_cov = np.linalg.inv(cov)
            return float(np.sqrt(max(cast(float, diff @ inv_cov @ diff), 0.0)))
        except np.linalg.LinAlgError:
            return float(np.linalg.norm(diff))


class IntentRouter:
    """Route symbolic intent across geometrically partitioned latent spaces."""

    def __init__(
        self,
        partitions: dict[str, LatentPartition],
        boundary_threshold: float = 2.5,
        tunnel_energy_scale: float = 0.1,
    ) -> None:
        self.partitions = partitions
        self.boundary_threshold = boundary_threshold
        self.tunnel_energy_scale = tunnel_energy_scale
        self.metric = WassersteinMetric()

    @classmethod
    def from_axes(cls, axes: RealityAxis | None = None) -> IntentRouter:
        """Create default epistemic/ontic/morphic partitions."""
        if axes is None:
            axes = RealityAxis.zero()
        base = np.array(
            [axes.obj_subj, axes.priv_pub, axes.var_inv, axes.pres_ext],
            dtype=np.float64,
        )
        partitions = {
            "epistemic": LatentPartition(
                name="epistemic",
                centroid=base + np.array([1.0, 0.0, 0.0, 0.0]),
                covariance=np.eye(4),
            ),
            "ontic": LatentPartition(
                name="ontic",
                centroid=base + np.array([0.0, 1.0, 0.0, 0.0]),
                covariance=np.eye(4),
            ),
            "morphic": LatentPartition(
                name="morphic",
                centroid=base + np.array([0.0, 0.0, 1.0, 0.0]),
                covariance=np.eye(4),
            ),
        }
        return cls(partitions=partitions)

    def route(self, intent_vector: NDArray[np.float64] | RealityAxis) -> RoutingDecision:
        """Route an intent vector to the closest partition."""
        point = self._to_vector(intent_vector)
        scores = {
            name: self.metric.distance(point, partition)
            for name, partition in self.partitions.items()
        }
        adjusted_scores = {
            name: distance - self._axis_bias(point, name) for name, distance in scores.items()
        }
        target = min(adjusted_scores, key=lambda name: adjusted_scores[name])
        distance = scores[target]
        requires_tunnel = distance > self.boundary_threshold
        tunnel_energy = (
            self._compute_tunnel_energy(point, self.partitions[target]) if requires_tunnel else 0.0
        )
        return RoutingDecision(
            target=target,
            distance=float(distance),
            requires_tunnel=requires_tunnel,
            tunnel_energy=float(tunnel_energy),
            alignment_scores={k: float(v) for k, v in scores.items()},
        )

    def _axis_bias(self, point: NDArray[np.float64], partition_name: str) -> float:
        """Prefer partitions aligned with dominant FEP+ axes."""
        if partition_name == "epistemic" and point[0] == max(point):
            return 1.0
        if partition_name == "ontic" and point[1] == max(point):
            return 1.0
        if partition_name == "morphic" and point[2] == max(point):
            return 1.0
        return 0.0

    def _compute_tunnel_energy(
        self, point: NDArray[np.float64], partition: LatentPartition
    ) -> float:
        distance = self.metric.distance(point, partition)
        return float(self.tunnel_energy_scale * max(distance - self.boundary_threshold, 0.0))

    @staticmethod
    def _to_vector(intent_vector: NDArray[np.float64] | RealityAxis) -> NDArray[np.float64]:
        if isinstance(intent_vector, RealityAxis):
            return np.array(
                [
                    intent_vector.obj_subj,
                    intent_vector.priv_pub,
                    intent_vector.var_inv,
                    intent_vector.pres_ext,
                ],
                dtype=np.float64,
            )
        vector = np.asarray(intent_vector, dtype=np.float64)
        if vector.size < 4:
            return np.pad(vector, (0, 4 - vector.size))
        return vector[:4]
