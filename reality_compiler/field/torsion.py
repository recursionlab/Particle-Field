from typing import Annotated

import numpy as np
import numpy.typing as npt
from pydantic import BaseModel, ConfigDict, Field, field_validator

from reality_compiler.operator_meta import OperatorMeta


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
        Validates that the tensor is Hermitian (T = T^H).
        Ensures that the semantic energy spectrum remains real-valued.
        """
        if v.ndim != 2 or v.shape[0] != v.shape[1]:
            raise ValueError("Torsion tensor must be a square matrix.")

        # For real-valued semantic space, Hermitian is equivalent to Symmetric
        if not np.allclose(v, v.conj().T, atol=1e-7):
            raise ValueError("Manifold Violation: TorsionTensor must be Hermitian.")
        return v

    @classmethod
    def create_identity(cls, dim: int) -> "TorsionTensor":
        """Euclidean ground state factory matching boundary field dimensions."""
        return cls(matrix=np.eye(dim, dtype=np.float64))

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
        The functional $\\Phi(u, v, w) = \text{Tr}(T \\cdot u \\cdot v \\cdot w)$ captures the
        non-associative volume anomaly in the semantic fiber bundle. It represents
        the Chern-Simons 3-form contraction where the Torsion matrix $T$ acts as
        the connection coefficient over the distinction field.
        """
        # Hamiltonian-based triple product contraction: Tr(T * u * v * w)
        # This gives Trace(T @ u @ v @ w) which for T=2I, u=v=w=I gives Trace(2I) = 2*dim
        return float(np.trace(self.matrix @ u @ v @ w).real)


# Register operator metadata (defined after class to avoid Pydantic field conflict)
TorsionTensor._meta = OperatorMeta(
    name="TorsionTensor",
    display_name="Torsion Tensor",
    domain="NDArray[float64]",
    codomain="TorsionTensor",
    description="Hermitian tensor representing semantic shear state with physical invariants validation",
    category="algebraic",
    version="0.1.0",
    author="RealityCompiler Team",
    dependencies=[],
    aliases=["torsion", "torsion_tensor", "semantic_shear"],
    tags=["algebraic", "torsion", "hermitian", "semantic_shear"],
    examples=["tensor = TorsionTensor(matrix=np.eye(32))", "radius = tensor.spectral_radius()"],
    mathematical_definition=None,
    stability_notes="Enforces Hermitian constraint; square matrix required"
)

# Register all operators with _meta attribute
from reality_compiler.operator_meta import register_operator

register_operator(TorsionTensor._meta)
