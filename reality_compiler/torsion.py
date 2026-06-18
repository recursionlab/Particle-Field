from typing import Annotated

import numpy as np
import numpy.typing as npt
from pydantic import BaseModel, ConfigDict, Field, field_validator


class TorsionTensor(BaseModel):
    """
    Represents the state of 'Semantic Shear' as a Hermitian tensor.
    Strictly validates physical invariants (Self-Adjointness).
    """

    model_config = ConfigDict(arbitrary_types_allowed=True)

    matrix: Annotated[
        npt.NDArray[np.float64], Field(description="The Torsion matrix representation")
    ]

    @field_validator("matrix")
    @classmethod
    def ensure_hermitian(cls, v: npt.NDArray[np.float64]) -> npt.NDArray[np.float64]:
        """
        Validates that the tensor is Hermitian (T = T^H) and strictly <= 32D.
        Ensures that the semantic energy spectrum remains real-valued within the 32D limit.
        """
        if v.ndim != 2 or v.shape[0] != v.shape[1]:
            raise ValueError("Torsion tensor must be a square matrix.")

        # STRICT 32D ENFORCEMENT
        if v.shape[0] > 32:
            raise ValueError(f"Manifold Violation: Dimensionality ({v.shape[0]}D) exceeds strict 32D limit.")

        # For real-valued semantic space, Hermitian is equivalent to Symmetric (Real sector)
        if not np.allclose(v, v.conj().T, atol=1e-7):
            raise ValueError("Manifold Violation: TorsionTensor must be Hermitian.")
        return v

    @classmethod
    def create_identity(cls, dim: int) -> "TorsionTensor":
        """Factory method to create a dimension-aware Euclidean ground state."""
        if dim > 32:
            raise ValueError(f"Requested dimension {dim} exceeds strict 32D limit.")
        matrix = np.eye(dim, dtype=np.float64)
        return cls(matrix=matrix)

    @property
    def dimension(self) -> int:
        return int(self.matrix.shape[0])

    @property
    def magnitude(self) -> float:
        """Returns the Frobenius norm of the shear."""
        return float(np.linalg.norm(self.matrix))

    def spectral_radius(self) -> float:
        """Calculates the maximum eigenvalue magnitude."""
        return float(np.max(np.abs(np.linalg.eigvals(self.matrix))))

    def trilinear_functional(self, u: np.ndarray, v: np.ndarray, w: np.ndarray) -> float:
        """
        Rigorous implementation of the Torsion 3-form functional.

        Geometric Interpretation:
        The functional $\\Phi(u, v, w) = \text{Tr}(T \\cdot [u, [v, w]])$ captures the
        non-associative volume anomaly in the semantic fiber bundle. It represents
        the Chern-Simons 3-form contraction where the Torsion matrix $T$ acts as
        the connection coefficient over the distinction field.
        """
        # Hamiltonian-based triple product contraction: Tr(T * [u, [v, w]])
        dim = self.dimension
        if u.shape != (dim, dim) or v.shape != (dim, dim) or w.shape != (dim, dim):
            raise ValueError(
                f"Algebraic Inconsistency: Input operators must match TorsionTensor dimension ({dim}x{dim})."
            )

        commutator_vw = v @ w - w @ v
        associator_uvw = u @ commutator_vw - commutator_vw @ u
        return float(np.trace(self.matrix @ associator_uvw).real)
