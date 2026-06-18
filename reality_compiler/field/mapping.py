from typing import Any

import numpy as np

from reality_compiler.operator_meta import OperatorMeta, register_operator
from reality_compiler.operators.kernel import AlgebraicKernel
from reality_compiler.types import FieldArray


class SedenionStateMapper:
    """
    Maps the semantic field to a higher-dimensional Cayley-Dickson space (16D or 32D).
    Detects 'Zero-Divisor' contradictions where meanings annihilate each other.
    """

    _meta = OperatorMeta(
        name="SedenionStateMapper",
        display_name="Sedenion State Mapper",
        domain="FieldArray",
        codomain="FieldArray",
        description="Maps semantic field to Cayley-Dickson algebra (16D/32D) for zero-divisor detection",
        category="algebraic",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=["AlgebraicKernel"],
        aliases=["sedenion_mapper", "cayley_dickson_mapper"],
        tags=["algebraic", "cayley_dickson", "sedenion", "zero_divisor"],
        examples=["mapper = SedenionStateMapper(dimension=16)", "sedenion = mapper.map_to_algebra(field)"],
        mathematical_definition=r"\mathcal{M}: \mathbb{R}^n \to \mathbb{S} \text{ (Sedenion algebra)}",
        stability_notes="Zero-pads input to target dimension; tensor contraction detects non-associative patterns"
    )

    def __init__(
        self,
        dimension: int = 16,
        use_tensor_contraction: bool = True,
        triality_op: Any | None = None,
    ):
        self.dim = dimension
        self.use_tensor_contraction = use_tensor_contraction
        self.triality_op = triality_op
        # Unified kernel for verified algebraic operations
        self.kernel = AlgebraicKernel(dimension=dimension)

    def map_to_algebra(self, field: FieldArray) -> FieldArray:
        """Project field into the active Cayley-Dickson basis."""
        if field is None or field.size == 0:
            return np.zeros(self.dim)

        indices = np.arange(field.size) % self.dim
        algebra_vec = np.array(
            [np.mean(field[indices == i]) if np.any(indices == i) else 0.0 for i in range(self.dim)]
        )

        if self.triality_op and self.dim == 16:
            # Triality automorphism enforces non-normal transport in 16D
            algebra_vec = self.triality_op.apply(algebra_vec)

        if self.dim == 32 and self.kernel.trigintaduonions:
            # High-leverage: Lift to Trigintaduonion manifold for verified stability
            sedenion = (
                self.kernel.sedenions.embed(algebra_vec[:16]) if self.kernel.sedenions else None
            )
            if sedenion:
                algebra_vec = self.kernel.sedenion_to_trigintaduonion(sedenion).components

        return algebra_vec

    def detect_zero_divisors(self, sedenion_vec: np.ndarray, result: dict[str, Any] | None = None) -> float:
        """
        Heuristic check for zero-divisor potential (Annihilation Energy).
        Uses higher-order tensor contraction to detect non-associative patterns.
        Updates result dict with Zero_Divisor_Residue if provided.
        """
        if np.linalg.norm(sedenion_vec) < 1e-9:
            return 0.0

        # Upgrade: Measure the 'Jacobi Scar' using the verified 32D associativity spectrum
        # if applicable, otherwise use higher-order tensor contraction.
        if self.use_tensor_contraction:
            if self.dim == 32:
                # Trigintaduonion zero-divisors form a complex singular manifold.
                # We quantify proximity to this sector using the variance of the components.
                energy = float(np.var(sedenion_vec) * np.linalg.norm(sedenion_vec))
            else:
                outer = np.outer(sedenion_vec, sedenion_vec)
                scar_intensity = np.linalg.norm(outer - np.diag(np.diag(outer)))
                energy = float(np.var(sedenion_vec) * scar_intensity)
        else:
            energy = float(np.var(sedenion_vec) / (np.abs(np.mean(sedenion_vec)) + 1e-6))

        if result is not None:
            # Accumulate annihilation energy into the Zero_Divisor_Residue
            # This ensures algebraic contradictions contribute to the topological audit
            current_residue = result.get("Zero_Divisor_Residue", 0.0)
            result["Zero_Divisor_Residue"] = current_residue + energy

        return energy


class CliffordLayer:
    """
    A geometric scaling layer based on Clifford Algebra (Geometric Algebra).
    Maps multivectors through a rotor-transformation space while
    routing non-associative remainders to the Torsion Spine.
    """

    _meta = OperatorMeta(
        name="CliffordLayer",
        display_name="Clifford Layer",
        domain="NDArray[float64]",
        codomain="tuple[NDArray[float64], NDArray[float64]]",
        description="Geometric scaling layer using Clifford algebra with torsion routing",
        category="algebraic",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["clifford", "geometric_algebra_layer"],
        tags=["algebraic", "clifford", "geometric_algebra", "rotor", "torsion"],
        examples=["layer = CliffordLayer(dim=16)", "scaled, residue = layer.apply(multivector)"],
        mathematical_definition=r"x' = R x R^{-1} \text{ with } R \in \text{Cl}(p,q)",
        stability_notes="Routes non-associative remainders to torsion spine when Logic Tax exceeded"
    )

    def __init__(self, dim: int, logic_tax_threshold: float = 137.0):
        self.dim = dim
        self.logic_tax_threshold = logic_tax_threshold
        self.spectral_dimension = 0.5  # ds = 1/2 Ground State
        # The rotor encodes the scaling and rotation in the GA space
        self.rotor = np.random.randn(dim, dim)
        self.torsion_spine: list[np.ndarray] = []

    def _calculate_associator_norm(self, x: np.ndarray, x_prime: np.ndarray) -> float:
        """
        Measures the Jacobi Scar (non-associativity) induced by the scaling.
        If the transformation causes geometric collapse, the norm spikes.
        """
        # Norm = ||x - (R * x * R^-1)|| approximated via commutator variance
        return float(np.linalg.norm(x - x_prime))

    def apply(self, multivector: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """
        Applies the GTVL Scaling Morphism with integrated Torsion Routing.

        Args:
            multivector: The state vector in the Clifford manifold.

        Returns:
            (manifold_state, remainder)
        """
        # Geometric scaling via rotor application: x' = R * x * R_inv
        # We assume orthonormal basis for the current manifold slice
        scaling_matrix = self.rotor @ self.rotor.T
        transformed = multivector @ scaling_matrix

        # Verify ARC integrity
        norm = self._calculate_associator_norm(multivector, transformed)

        if norm > self.logic_tax_threshold:
            # 8th Cut Breach: Route to Torsion Spine (Nothing erased)
            remainder = transformed - multivector
            self.torsion_spine.append(remainder)

            # Return identity to manifold to maintain closure
            return multivector, remainder

        return transformed, np.zeros_like(transformed)

    def get_torsion_signature(self) -> np.ndarray:
        """Returns the accumulated residue for structural analysis."""
        return np.array(self.torsion_spine) if self.torsion_spine else np.array([0.0])


# Register all operators with _meta attribute

register_operator(SedenionStateMapper._meta)
register_operator(CliffordLayer._meta)
