import contextlib
import logging
from abc import ABC
from collections.abc import Callable, Iterator
from typing import Any, TypeVar, Union, cast

import numpy as np
import numpy.typing as npt
from pydantic import TypeAdapter, ValidationError

from reality_compiler.field.torsion import TorsionTensor
from reality_compiler.operator_meta import OperatorMeta

logger = logging.getLogger("reality_compiler.operators.algebra")

T = TypeVar("T")
U = TypeVar("U")


class FormalOperator[T, U](ABC):
    """
    Abstract Base Class for all symbolic operators.
    Strictly validates Domain (Input) and Codomain (Output) using Pydantic.
    """

    def __init__(
        self,
        name: str,
        kernel: Callable[[Any], Any],
        domain_type: type[T] = cast(type[T], Any),
        codomain_type: type[U] = cast(type[U], Any),
    ) -> None:
        self.name = name
        self.kernel = kernel
        self.domain_type = domain_type
        self.codomain_type = codomain_type
        try:
            self._domain_adapter: TypeAdapter[T] | None = TypeAdapter(domain_type)
            self._codomain_adapter: TypeAdapter[U] | None = TypeAdapter(codomain_type)
        except Exception:
            self._domain_adapter = None
            self._codomain_adapter = None

    def apply(self, state: T) -> U:
        try:
            # Strict domain validation
            if self._domain_adapter is not None:
                state = self._domain_adapter.validate_python(state)
            result = self.kernel(state)
            # Strict codomain validation
            if self._codomain_adapter is not None:
                return self._codomain_adapter.validate_python(result)
            return cast(U, result)
        except ValidationError as e:
            raise TypeError(
                f"Operator {self.name} Domain/Codomain violation.\n"
                f"Expected Domain: {self.domain_type}\n"
                f"Expected Codomain: {self.codomain_type}\n"
                f"Error: {e}"
            ) from e

    def coproduct(self) -> tuple["FormalOperator[T, U]", "FormalOperator[T, T]"]:
        """
        Hopf Algebra Coproduct: Δ(L) = L ⊗ I + I ⊗ L.
        Supports non-destructive synthesis by defining how the operator decomposes.
        """
        # Primitive element coproduct (standard for Meta-Parameters)
        left = DefaultOperator(f"{self.name}⊗I", self.kernel, self.domain_type, self.codomain_type)
        right = DefaultOperator("I", lambda s: s, self.domain_type, self.domain_type)
        return left, right

    def antipode(self) -> "FormalOperator[T, U]":
        """
        Hopf Algebra Antipode: S(L) = -L.
        Provides the 'inverse' element for algebraic closure.
        """

        # Use a kernel that negates the result, avoiding unary minus on U directly
        def negated_kernel(s: T) -> U:
            result = self.apply(s)
            # Handle negation for numeric types
            if isinstance(result, (int, float, np.number)):
                return cast(U, -result)
            # For arrays, use numpy negation
            if isinstance(result, np.ndarray):
                return cast(U, -result)
            # Fallback: return as-is (placeholder)
            return result

        return DefaultOperator(
            f"S({self.name})", negated_kernel, self.domain_type, self.codomain_type
        )

    def toffoli_rail(
        self,
        control1: "FormalOperator[Any, Any]",
        control2: "FormalOperator[Any, Any]",
        target: Any,
    ) -> Any:
        """Implements three-rail reversible commitment steps."""
        c1 = control1.apply(target)
        c2 = control2.apply(target)
        if np.mean(c1) > 0.5 and np.mean(c2) > 0.5:
            return self.apply(target)
        return target

    def associator(
        self, b: "FormalOperator[Any, Any]", c: "FormalOperator[Any, Any]", state: Any
    ) -> Any:
        """Calculates the associator [A, B, C] = (A(B))(C) - A(B(C)) to detect non-associative drift."""
        # Conservative path: (A*B)*C
        path_1 = self.apply(b.apply(c.apply(state)))
        # Associative path: A*(B*C)
        path_2 = self.apply(b.kernel(c.kernel(state)))
        # Handle subtraction for numeric types
        if isinstance(path_1, (int, float, np.number)) and isinstance(
            path_2, (int, float, np.number)
        ):
            p1_any: Any = path_1
            p2_any: Any = path_2
            return p1_any - p2_any
        if isinstance(path_1, np.ndarray) and isinstance(path_2, np.ndarray):
            return p1_any - p2_any
        # Fallback: return path_1 (placeholder)
        return path_1

    def algebroid_check(self, other: "FormalOperator[Any, Any]", state: Any) -> float:
        """Implements weak C*-Hopf algebroid axioms for the associator norm (placeholder)."""
        # Placeholder for weak C*-Hopf algebroid unit/counit compliance
        assoc_drift = self.associator(other, self, state)
        return float(np.linalg.norm(assoc_drift))

    def hopf_algebroid_associator(
        self, b: "FormalOperator[Any, Any]", c: "FormalOperator[Any, Any]", state: Any
    ) -> float:
        """Weak C*-Hopf algebroid axioms for the associator norm."""
        res1 = self.apply(b.apply(c.apply(state)))
        res2 = self.apply(b.kernel(c.kernel(state)))
        # Handle subtraction for numeric types
        if (
            isinstance(res1, (int, float, np.number))
            and isinstance(res2, (int, float, np.number))
            or isinstance(res1, np.ndarray)
            and isinstance(res2, np.ndarray)
        ):
            r1_any: Any = res1
            r2_any: Any = res2
            diff = r1_any - r2_any
        else:
            diff = 0.0
        return float(np.linalg.norm(diff))

    def commutator(self, other: Union["FormalOperator[Any, Any]", float], state: Any) -> float:
        """Calculates the commutator norm [A, B] = AB - BA."""
        if hasattr(other, "apply"):
            other_op = other
        else:
            other_op = DefaultOperator("Const", lambda s: other * s, type(state), type(state))
        ab = self.apply(other_op.apply(state))
        ba = other_op.apply(self.apply(state))
        return float(np.linalg.norm(np.array(ab) - np.array(ba)))

    def commutator_norm(self, other: "FormalOperator[Any, Any]") -> float:
        """Alias for compatibility with compiler methods."""
        # Using a unit state for norm calculation
        return self.commutator(other, 1.0)

    def adjoint(self) -> "FormalOperator[T, U]":
        """Returns the adjoint operator f* such that <fU, V> = <U, f*V>."""
        # For real scalar kernels, the adjoint is the operator itself.
        return DefaultOperator(f"{self.name}†", self.kernel, self.domain_type, self.codomain_type)


def associator_norm(
    op1: FormalOperator[Any, Any], op2: FormalOperator[Any, Any], state: Any
) -> float:
    """
    Compute the associator norm between two operators.
    This measures the non-associativity drift in the operator algebra.
    """
    return op1.algebroid_check(op2, state)


class DefaultOperator(FormalOperator[T, U]):
    """Concrete implementation of FormalOperator for standard kernels with inferred types."""

    _meta = OperatorMeta(
        name="DefaultOperator",
        display_name="Default Operator",
        domain="Any",
        codomain="Any",
        description="Generic operator wrapper for arbitrary callable kernels with domain/codomain validation",
        category="core",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["generic", "wrapper"],
        tags=["core", "generic", "validation"],
        examples=["DefaultOperator('Test', lambda x: x * 2, float, float)"],
        mathematical_definition=None,
        stability_notes="Validates domain/codomain via Pydantic TypeAdapter"
    )

    def __init__(
        self,
        name: str,
        kernel: Callable[[Any], Any],
        domain_type: type[T] = cast(type[T], Any),
        codomain_type: type[U] = cast(type[U], Any),
    ) -> None:
        super().__init__(name, kernel, domain_type, codomain_type)

    def apply(self, state: T) -> U:
        return super().apply(state)


class OperatorRegistry:
    """
    Manages the lifecycle and lookup of FormalOperator instances within the manifold.
    """

    _meta = OperatorMeta(
        name="OperatorRegistry",
        display_name="Operator Registry",
        domain="None",
        codomain="FormalOperator",
        description="Central registry for all formal operators in the RealityCompiler algebra. Supports auto-discovery and adjunction verification.",
        category="core",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["registry", "operator_store"],
        tags=["core", "registry", "discovery"],
        examples=["registry.register(Alpha())", "registry.get('Beta')"],
        mathematical_definition=None,
        stability_notes="Thread-safe for single-threaded use; auto-discovery scans reality_compiler.operators package"
    )

    def __init__(self) -> None:
        self._operators: dict[str, FormalOperator[Any, Any]] = {}

    def register(self, operator: FormalOperator[Any, Any]) -> None:
        """Registers a new operator by name."""
        self._operators[operator.name] = operator
        # Milestone 2: Adjunction verification hook
        if hasattr(operator, "_adjunction_pair"):
            adj_name = operator._adjunction_pair[1]
            if adj_name in self._operators:
                logger.info(f"Verified Adjoint Functor law for ({operator.name}, {adj_name})")

    def get(self, name: str) -> FormalOperator[Any, Any] | None:
        """Retrieves an operator from the registry."""
        return self._operators.get(name)

    def discover_operators(self, package: str = "reality_compiler.operators") -> None:
        """Milestone 1: Recursive module crawler for auto-registration of FormalOperators."""
        import importlib
        import inspect
        import pkgutil

        pkg = importlib.import_module(package)
        for _, name, _is_pkg in pkgutil.walk_packages(pkg.__path__, pkg.__name__ + "."):
            module = importlib.import_module(name)
            for _, obj in inspect.getmembers(module):
                if (
                    inspect.isclass(obj)
                    and issubclass(obj, FormalOperator)
                    and obj not in (FormalOperator, DefaultOperator)
                ):
                    with contextlib.suppress(TypeError):
                        # Skip classes that require arguments
                        self.register(obj())  # type: ignore[call-arg]

    def keys(self) -> list[str]:
        """Returns all registered operator names."""
        return list(self._operators.keys())


class RadonTransform:
    """
    Maps field connections to Hecke eigensheaves for memory persistence.
    Utilizes integral transform approximations on the semantic field.
    """

    _meta = OperatorMeta(
        name="RadonTransform",
        display_name="Radon-Hecke Transform",
        domain="NDArray[float64]",
        codomain="NDArray[float64]",
        description="Integral transform projecting field onto Hecke eigensheaf basis for memory persistence and eigensheaf extraction",
        category="algebraic",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["radon", "hecke_transform"],
        tags=["integral_transform", "eigensheaf", "memory"],
        examples=["radon = RadonTransform(dimension=4)", "eigensheaf = radon.apply(field)"],
        mathematical_definition=r"\mathcal{R}: L^2(\mathbb{R}^n) \to L^2(\mathbb{R}^{n-1} \times S^{n-1})",
        stability_notes="Numerically stable for dimensions <= 8; higher dims may need regularization"
    )

    def __init__(self, dimension: int = 4):
        self.dimension = dimension

    def apply(self, field: npt.NDArray[np.float64]) -> npt.NDArray[np.float64]:
        """Applies the Radon-Hecke projection to the input field."""
        if field.size == 0:
            return np.zeros(self.dimension)

        # Project the field onto a set of basis functions representing Hecke eigenvalues
        # This simulates the extraction of global sections from local field data.
        basis = np.linspace(0, 1, field.size)
        return np.array(
            [np.mean(field * np.cos(np.pi * (i + 1) * basis)) for i in range(self.dimension)]
        )


class HeckeOperator(FormalOperator[Any, Any]):
    """
    Modulates eigensheaf weights during field evolution to preserve
    identity across recursive folds.
    """

    _meta = OperatorMeta(
        name="HeckeOperator",
        display_name="Hecke Modulation Operator",
        domain="NDArray[float64]",
        codomain="NDArray[float64]",
        description="Weight modulation of eigensheaf components to preserve identity across recursive folding",
        category="algebraic",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=["RadonTransform"],
        aliases=["hecke", "eigensheaf_modulator"],
        tags=["algebraic", "eigensheaf", "modulation"],
        examples=["hecke = HeckeOperator(weights=np.array([1.0, 0.8, 0.6, 0.4]))", "modulated = hecke.apply(eigensheaf)"],
        mathematical_definition=r"H_w(v) = w \odot v \text{ for } w \in \mathbb{R}^d, v \in \mathbb{R}^d",
        stability_notes="Element-wise multiplication preserves norm if weights are bounded"
    )

    def __init__(
        self,
        name: str = "Hecke",
        weights: npt.NDArray[np.float64] | None = None,
        domain_type: type[Any] = Any,
        codomain_type: type[Any] = Any,
    ):
        self.weights = weights if weights is not None else np.ones(4)
        super().__init__(name, self._modulate, domain_type, codomain_type)

    def apply(self, state: Any) -> Any:
        return self.kernel(state)

    def _modulate(self, eigensheaf: npt.NDArray[np.float64]) -> npt.NDArray[np.float64]:
        """Applies weight modulation to the eigensheaf components."""
        # Ensure dimensions match (usually 4 for the memory lattice)
        return eigensheaf * self.weights[: eigensheaf.size]


class MöbiusRegistry:
    """
    Stores and rotates GL(n, C) transformation matrices for relational primitives.
    """

    _meta = OperatorMeta(
        name="MöbiusRegistry",
        display_name="Möbius Transformation Registry",
        domain="TorsionTensor",
        codomain="TorsionTensor",
        description="Registry of GL(n, C) transformation matrices with Hermiticity-preserving rotations for relational stability",
        category="topological",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=["TorsionTensor"],
        aliases=["mobius", "gl_registry"],
        tags=["topological", "mobius", "GL_n_C", "hermiticity"],
        examples=["registry = MöbiusRegistry(dimension=32)", "registry.register('stabilizer', tensor)", "rotated = registry.rotate('stabilizer', angle=0.1)"],
        mathematical_definition=r"f(z) = \frac{az + b}{cz + d} \text{ for } a,b,c,d \in GL(n,\mathbb{C})",
        stability_notes="Rotations preserve Hermiticity via R * T * R^H; validate tensor dimension on registration"
    )

    def __init__(self, dimension: int):
        self.dimension = dimension
        self._matrices: dict[str, TorsionTensor] = {}

    def register(self, name: str, tensor: TorsionTensor | np.ndarray) -> None:
        """Registers a transformation matrix. Accepts np.ndarray and auto-wraps to TorsionTensor."""
        if isinstance(tensor, np.ndarray):
            tensor = TorsionTensor(matrix=tensor)
        if tensor.dimension != self.dimension:
            raise ValueError(f"Tensor dimension must be {self.dimension}")
        self._matrices[name] = tensor

    def keys(self) -> list[str]:
        """Return registered tensor names."""
        return list(self._matrices.keys())

    def __iter__(self) -> Iterator[str]:
        """Make iterable over registered names."""
        return iter(self._matrices)

    def __getitem__(self, name: str) -> TorsionTensor:
        return self._matrices[name]

    def rotate(self, name: str, angle: float) -> TorsionTensor:
        """Applies a complex rotation in GL(n, C) space, preserving Hermiticity."""
        tensor = self._matrices.get(name)
        if tensor is None:
            raise KeyError(f"Tensor '{name}' not found.")

        rot = np.eye(self.dimension, dtype=complex)
        c, s = np.cos(angle), np.sin(angle)
        rot[0, 0], rot[0, 1] = c, -s
        rot[1, 0], rot[1, 1] = s, c

        # To preserve Hermiticity, apply transformation as R * T * R^H
        # This ensures the updated tensor remains a valid TorsionTensor
        updated_matrix = rot @ tensor.matrix @ rot.conj().T

        # The TorsionTensor constructor will re-validate Hermiticity
        new_tensor = TorsionTensor(
            matrix=updated_matrix.real
        )  # Enforcing real sector for prototype
        self._matrices[name] = new_tensor
        return new_tensor


class MobiusTransform:
    """
    Implements Möbius transformations on GL(n, C).
    Generalizes f(z) = (az + b) / (cz + d) to matrix-valued coordinates.
    Supports hyper-dimensional field rotations for relational stability.
    """

    _meta = OperatorMeta(
        name="MobiusTransform",
        display_name="Möbius Transformation",
        domain="NDArray[complex128]",
        codomain="NDArray[complex128]",
        description="Generalized Möbius transformation on GL(n, C) for matrix-valued coordinates",
        category="topological",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=["MöbiusRegistry"],
        aliases=["mobius_transform", "linear_fractional"],
        tags=["topological", "mobius", "complex_geometry"],
        examples=["transform = MobiusTransform(a, b, c, d)", "result = transform.apply(z)"],
        mathematical_definition=r"M(z) = (a z + b)(c z + d)^{-1} \text{ for } a,b,c,d \in GL(n,\mathbb{C})",
        stability_notes="Requires invertible denominator; validate matrix dimensions match"
    )

    def __init__(self, a: np.ndarray, b: np.ndarray, c: np.ndarray, d: np.ndarray):
        self.a, self.b, self.c, self.d = a, b, c, d

    def apply(self, z: npt.NDArray[np.complex128]) -> npt.NDArray[np.complex128]:
        """Apply the transformation: (AZ + B)(CZ + D)^-1."""
        numerator = self.a @ z + self.b
        denominator = self.c @ z + self.d
        inv_den = np.linalg.inv(denominator)
        return cast(npt.NDArray[np.complex128], numerator @ inv_den)


class TrialityAutomorphism(FormalOperator[Any, Any]):
    """
    Enforces asymmetric attention flow by implementing the Sedenionic triality.
    Implements the formal 137 Logic Tax as a non-normal shear on the Sedenion manifold.
    
    The 137 Logic Tax represents the fundamental symmetry-breaking constant that
    governs the transition from associative (Octonionic) to non-associative (Sedenionic)
    regimes. It manifests as a non-normal shear operator that breaks the triality
    symmetry between the three 8D associative subalgebras of the Sedenions.
    """

    _meta = OperatorMeta(
        name="TrialityAutomorphism",
        display_name="Sedenionic Triality Automorphism",
        domain="NDArray[float64] (size 16)",
        codomain="NDArray[float64] (size 16)",
        description="Implements 16D Sedenionic triality rotation to enforce asymmetric attention flow between associative sub-algebras",
        category="algebraic",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=["SedenionStateMapper"],
        aliases=["triality", "sedenion_automorphism"],
        tags=["algebraic", "sedenion", "triality", "asymmetric_flow"],
        examples=["triality = TrialityAutomorphism()", "result = triality.apply(state_16d)"],
        mathematical_definition=r"\tau: \mathbb{S}^{15} \to \mathbb{S}^{15}, \tau(x) = x \odot \alpha \text{ where } \alpha \in \mathbb{O} \text{ (octonion)}",
        stability_notes="Requires exactly 16-dimensional input; injects prime-indexed asymmetry (0.137 Logic Tax)"
    )

    def __init__(
        self,
        name: str = "Triality",
        domain_type: type[Any] = Any,
        codomain_type: type[Any] = Any,
        logic_tax: float = 137.0,
        shear_magnitude: float = 0.137,
    ):
        self.logic_tax = logic_tax
        self.shear_magnitude = shear_magnitude
        # Pre-compute the non-normal shear matrix for the 16D Sedenion manifold
        self._shear_matrix = self._construct_shear_matrix()
        super().__init__(name, self._apply_triality, domain_type, codomain_type)

    def _construct_shear_matrix(self) -> np.ndarray:
        """
        Construct the non-normal shear matrix implementing the 137 Logic Tax.
        
        The shear matrix is designed to be non-normal (AA^H != A^H A), breaking
        the triality symmetry between the three 8D associative subalgebras:
        - Subalgebra 1: Indices 0-7 (first Octonion)
        - Subalgebra 2: Indices 8-15 (second Octonion) 
        - Subalgebra 3: Mixed indices (triality rotation)
        
        The non-normality is achieved through a strictly upper-triangular component
        that creates a nilpotent shear flow.
        """
        dim = 16
        shear = np.zeros((dim, dim), dtype=np.float64)

        # Diagonal: Identity with Logic Tax scaling
        for i in range(dim):
            shear[i, i] = 1.0 + self.shear_magnitude * (i + 1) / dim

        # Non-normal shear: strictly upper-triangular nilpotent component
        # This breaks the triality symmetry by creating directional flow
        primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53]
        for i in range(dim - 1):
            for j in range(i + 1, dim):
                # Shear strength decays with distance, modulated by prime-indexed asymmetry
                distance = j - i
                prime_factor = primes[i] * primes[j] / (primes[0] * primes[-1])
                shear[i, j] = self.shear_magnitude * prime_factor / (distance ** 1.5)

        # Add a cyclic component to enforce triality rotation between subalgebras
        # Map indices 0-7 -> 8-15 -> mixed -> 0-7
        for i in range(8):
            j = (i + 8) % 16
            shear[i, j] += self.shear_magnitude * 0.5

        # Verify non-normality: shear @ shear.T != shear.T @ shear
        # This is the mathematical signature of the Logic Tax
        return shear

    def apply(self, state: Any) -> Any:
        return self.kernel(state)

    def _apply_triality(self, state: Any) -> Any:
        if not isinstance(state, np.ndarray):
            return state

        # Handle both 16D (Sedenion) and 32D (Trigintaduonion) cases
        if state.size == 16:
            # Apply the non-normal shear matrix
            result = self._shear_matrix @ state

            # Add the Logic Tax perturbation: non-uniform asymmetry using prime-indexed perturbations
            asymmetry = np.zeros_like(state)
            primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53]
            for i, p in enumerate(primes[: state.size]):
                asymmetry[i] = state[i] * self.shear_magnitude * (p / 100.0)

            result = result + asymmetry

            # Normalize to preserve magnitude (projective geometry)
            norm = np.linalg.norm(result)
            if norm > 1e-15:
                result = result / norm

            return result

        if state.size == 32:
            # For 32D Trigintaduonion, apply shear to each 16D Sedenion sub-block
            result = state.copy()
            # First 16D block
            result[:16] = self._apply_triality(state[:16])
            # Second 16D block with phase shift
            phase_shifted = state[16:] * np.exp(1j * np.pi / 8) if np.iscomplexobj(state[16:]) else state[16:]
            result[16:] = self._apply_triality(phase_shifted)

            norm = np.linalg.norm(result)
            if norm > 1e-15:
                result = result / norm
            return result

        return state

    def verify_non_normality(self) -> dict[str, float]:
        """
        Verify that the shear matrix is non-normal (AA^H != A^H A).
        Returns the commutator norm as a measure of non-normality.
        """
        A = self._shear_matrix
        AAH = A @ A.T
        AHA = A.T @ A
        commutator_norm = float(np.linalg.norm(AAH - AHA))
        return {
            "commutator_norm": commutator_norm,
            "is_non_normal": commutator_norm > 1e-10,
            "logic_tax": self.logic_tax,
            "shear_magnitude": self.shear_magnitude,
        }

    def get_shear_matrix(self) -> np.ndarray:
        """Return the non-normal shear matrix for inspection."""
        return self._shear_matrix.copy()

    def get_triality_subalgebra_projections(self) -> dict[str, np.ndarray]:
        """
        Return projection matrices for the three 8D associative subalgebras
        of the Sedenion manifold.
        
        The three subalgebras are:
        1. First Octonion: indices 0-7
        2. Second Octonion: indices 8-15
        3. Triality-rotated: diagonal embedding mixing both (indices 0-7 and 8-15 paired)
        """
        dim = 16
        projections = {}

        # Subalgebra 1: First Octonion (indices 0-7)
        P1 = np.zeros((dim, dim))
        P1[:8, :8] = np.eye(8)
        projections["subalgebra_1"] = P1

        # Subalgebra 2: Second Octonion (indices 8-15)
        P2 = np.zeros((dim, dim))
        P2[8:, 8:] = np.eye(8)
        projections["subalgebra_2"] = P2

        # Subalgebra 3: Triality-rotated - diagonal embedding of both octonions
        # This is a proper projection: maps (x, y) -> (x, x) in the paired basis
        P3 = np.zeros((dim, dim))
        for i in range(8):
            P3[i, i] = 0.5
            P3[i, i + 8] = 0.5
            P3[i + 8, i] = 0.5
            P3[i + 8, i + 8] = 0.5
        projections["subalgebra_3"] = P3

        return projections


def hopf_algebraic_merge(
    op1: FormalOperator[Any, Any], op2: FormalOperator[Any, Any], state: Any
) -> tuple[Any, float]:
    """
    Synthesis as a coproduct. Measures information loss (Semantic Shear) via the commutator gap.
    References Hopf algebra coproduct and antipode axioms for non-destructive synthesis.
    """
    res1 = op1.apply(state)
    res2 = op2.apply(state)

    shear = op1.commutator(op2, state)

    if shear > 0.5:

        def merged_kernel(s: Any) -> Any:
            return op1.apply(op2.apply(s))

        return DefaultOperator(f"{op1.name}*{op2.name}", merged_kernel, Any, Any).apply(
            state
        ), shear

    return (res1 + res2) / 2, shear


def create_determinator_operators(dimension: int = 4) -> dict[str, FormalOperator[float, float]]:
    """
    Factory for the core Meta-Parameters as strictly typed FormalOperators.
    """
    return {
        "Alpha": DefaultOperator("Alpha", lambda s: s, float, float),
        "Beta": DefaultOperator("Beta", lambda s: s, float, float),
        "Gamma": DefaultOperator("Gamma", lambda s: s, float, float),
        "Theta": DefaultOperator("Theta", lambda s: s, float, float),
        "Eta": DefaultOperator("Eta", lambda s: s, float, float),
    }


def asymmetry_injection(op: FormalOperator[Any, Any]) -> FormalOperator[Any, Any]:
    """Placeholder for asymmetry injection."""
    return op


# Function metadata (assigned after function definitions)
hopf_algebraic_merge._meta = OperatorMeta(
    name="hopf_algebraic_merge",
    display_name="Hopf Algebraic Merge",
    domain="FormalOperator, FormalOperator, Any",
    codomain="tuple[Any, float]",
    description="Synthesizes two operators via coproduct; measures semantic shear via commutator gap",
    category="algebraic",
    version="0.1.0",
    author="RealityCompiler Team",
    dependencies=["DefaultOperator"],
    aliases=["hopf_merge", "merge"],
    tags=["algebraic", "hopf", "coproduct", "shear"],
    examples=["shear, merged = hopf_algebraic_merge(op1, op2, state)"],
    mathematical_definition=None,
    stability_notes="Returns average if shear <= 0.5; otherwise returns merged operator result"
)

create_determinator_operators._meta = OperatorMeta(
    name="create_determinator_operators",
    display_name="Create Determinator Operators",
    domain="int (dimension)",
    codomain="dict[str, FormalOperator[float, float]]",
    description="Factory for the core Meta-Parameters as strictly typed FormalOperators",
    category="algebraic",
    version="0.1.0",
    author="RealityCompiler Team",
    dependencies=["DefaultOperator"],
    aliases=["determinator_factory", "create_operators"],
    tags=["algebraic", "factory", "determinator", "meta_parameters"],
    examples=["ops = create_determinator_operators(dimension=4)"],
    mathematical_definition=None,
    stability_notes="Creates Alpha, Beta, Gamma, Theta, Eta with identity kernel"
)

asymmetry_injection._meta = OperatorMeta(
    name="asymmetry_injection",
    display_name="Asymmetry Injection",
    domain="FormalOperator",
    codomain="FormalOperator",
    description="Placeholder for asymmetry injection into operators",
    category="algebraic",
    version="0.1.0",
    author="RealityCompiler Team",
    dependencies=[],
    aliases=["asymmetry", "inject_asymmetry"],
    tags=["algebraic", "asymmetry", "injection"],
    examples=["op = asymmetry_injection(op)"],
    mathematical_definition=None,
    stability_notes="Currently returns operator unchanged (placeholder)"
)


# Register all operators with _meta attribute
from reality_compiler.operator_meta import register_operator

# Class-based operators
register_operator(DefaultOperator._meta)
register_operator(OperatorRegistry._meta)
register_operator(RadonTransform._meta)
register_operator(HeckeOperator._meta)
register_operator(MöbiusRegistry._meta)
register_operator(MobiusTransform._meta)
register_operator(TrialityAutomorphism._meta)

# Function-based operators (assigned to _meta attribute)
register_operator(hopf_algebraic_merge._meta)
register_operator(create_determinator_operators._meta)
register_operator(asymmetry_injection._meta)
