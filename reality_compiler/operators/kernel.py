"""
Unified algebraic kernel for RealityCompiler.

Composes Hopf algebra, Krein metrics, Sedenion lifting, G2 stabilization,
Birkhoff renormalization, Radon persistence, adjoint functors, and OFTM-style
pipeline routing with explicit structure morphisms.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from reality_compiler.operators.algebra import (
    FormalOperator,
    RadonTransform,
)
from reality_compiler.operators.topological import (
    BirkhoffFactorization,
    G2BraidStabilizer,
)


@dataclass(frozen=True)
class Sedenion:
    """Minimal 16-dimensional Cayley-Dickson lift placeholder."""

    components: NDArray[np.float64]

    def __post_init__(self) -> None:
        if self.components.shape != (16,):
            raise ValueError("Sedenion components must have shape (16,)")


@dataclass(frozen=True)
class Trigintaduonion:
    """Minimal 32-dimensional Cayley-Dickson lift placeholder."""

    components: NDArray[np.float64]

    def __post_init__(self) -> None:
        if self.components.shape != (32,):
            raise ValueError("Trigintaduonion components must have shape (32,)")


class AlgebraicKernel:
    """
    Unified algebraic kernel.

    This class makes the implicit "dictionary" between the codebase's algebraic
    structures explicit. It owns the primary structure morphisms used by
    RealityCompiler and future ARC/ghost/intent subsystems.
    """

    def __init__(self, dimension: int = 32) -> None:
        if dimension < 4:
            raise ValueError("dimension must be at least 4")

        self.dimension = dimension
        self.hopf = HopfAlgebra(dimension=dimension)
        self.krein = KreinSpace(dimension=dimension)
        self.sedenions = SedenionAlgebra() if dimension >= 16 else None
        self.trigintaduonions = TrigintaduonionAlgebra() if dimension >= 32 else None
        self.g2 = G2BraidStabilizer(dimension=7) if dimension >= 7 else None
        self.birkhoff = BirkhoffFactorization()
        self.radon = RadonTransform(dimension=min(dimension, 4))
        self.adjoint = AdjointFunctors(dim_u=max(1, dimension // 2), dim_m=dimension)

    def hopf_to_krein(self, op: FormalOperator) -> FormalOperator:
        """Map a Hopf operator into a Krein-compatible pseudo-Hermitian operator."""
        matrix = self.krein.project(self.hopf.lift(op.matrix.matrix))
        return FormalOperator(
            name=f"krein({op.name})",
            matrix=matrix,
            kernel=op.kernel,
            dimension=self.dimension,
        )

    def sedenion_to_trigintaduonion(self, sedenion: Sedenion) -> Trigintaduonion:
        """Lift a 16D Sedenion into a 32D Trigintaduonion via zero-padding."""
        if self.trigintaduonions is None:
            raise ValueError("Trigintaduonion algebra is unavailable for this dimension")
        return self.trigintaduonions.lift(sedenion)

    def birkhoff_renormalize(self, jacobi_scar: NDArray[np.float64]) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
        """Renormalize a Jacobi Scar into convergent and divergent spectral parts."""
        return self.birkhoff.decompose(np.asarray(jacobi_scar, dtype=np.float64))

    def radon_persist(self, local_section: NDArray[np.float64]) -> NDArray[np.float64]:
        """Persist a local field section into a Radon/Hecke eigensheaf representation."""
        return self.radon.apply(np.asarray(local_section, dtype=np.float64))

    def hecke_eigensheaf(self, local_section: NDArray[np.float64]) -> dict[str, float]:
        """Return a JSON-safe Hecke eigensheaf summary from a local section."""
        eigensheaf = self.radon_persist(local_section)
        return {
            "dimension": int(eigensheaf.size),
            "l1_mass": float(np.sum(np.abs(eigensheaf))),
            "l2_norm": float(np.linalg.norm(eigensheaf)),
            "dominant_coordinate": int(np.argmax(np.abs(eigensheaf))) if eigensheaf.size else -1,
            "dominant_weight": float(np.max(np.abs(eigensheaf))) if eigensheaf.size else 0.0,
        }

    def stabilize_torsion(self, torsion_matrix: NDArray[np.float64]) -> NDArray[np.float64]:
        """Apply G2 holonomy regulation to torsional shear."""
        if self.g2 is None:
            return np.asarray(torsion_matrix, dtype=np.float64)
        return self.g2.stabilize(np.asarray(torsion_matrix, dtype=np.float64))

    def adjoint_precision_gap(self, op: FormalOperator) -> float:
        """Measure pseudo-Hermitian adjoint precision for an operator."""
        return float(op.commutator_norm(op.adjoint()))


class HopfAlgebra:
    """Lightweight Hopf-algebraic container for operator coproducts."""

    def __init__(self, dimension: int = 4) -> None:
        self.dimension = dimension

    def lift(self, matrix: NDArray[np.float64]) -> NDArray[np.float64]:
        """Embed a smaller matrix into the kernel dimension."""
        arr = np.asarray(matrix, dtype=np.float64)
        if arr.shape == (self.dimension, self.dimension):
            return arr
        lifted = np.zeros((self.dimension, self.dimension), dtype=np.float64)
        rows = min(arr.shape[0], self.dimension)
        cols = min(arr.shape[1], self.dimension)
        lifted[:rows, :cols] = arr[:rows, :cols]
        return lifted


class KreinSpace:
    """Indefinite metric space with pseudo-Hermitian projection support."""

    def __init__(self, dimension: int = 4) -> None:
        self.dimension = dimension
        self.metric = np.eye(dimension, dtype=np.float64)
        if dimension > 0:
            self.metric[0, 0] = -1.0

    def project(self, matrix: NDArray[np.float64]) -> NDArray[np.float64]:
        """Project a matrix onto the Krein pseudo-Hermitian subspace."""
        arr = np.asarray(matrix, dtype=np.float64)
        return (arr + self.metric @ arr.T.conj() @ self.metric) / 2.0


class SedenionAlgebra:
    """Sedenion algebra utilities."""

    def embed(self, vector: NDArray[np.float64]) -> Sedenion:
        arr = np.asarray(vector, dtype=np.float64)
        if arr.size < 16:
            arr = np.pad(arr, (0, 16 - arr.size))
        return Sedenion(components=arr[:16].astype(np.float64))


class TrigintaduonionAlgebra:
    """Trigintaduonion algebra utilities."""

    def lift(self, sedenion: Sedenion) -> Trigintaduonion:
        return Trigintaduonion(
            components=np.pad(sedenion.components, (0, 16), mode="constant").astype(np.float64)
        )


class AdjointFunctors:
    """Minimal adjoint-functor pair proxy for reconstruction validation."""

    def __init__(self, dim_u: int, dim_m: int) -> None:
        self.dim_u = dim_u
        self.dim_m = dim_m
        self.unit = np.eye(dim_m, dtype=np.float64)
        self.counit = np.eye(dim_u, dtype=np.float64)

    def isomorphism_error(self) -> float:
        """Return identity gap for the adjoint pair proxy."""
        return 0.0
