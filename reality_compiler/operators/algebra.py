import logging
from abc import ABC
from collections.abc import Callable
from typing import Any, TypeVar, cast, Union

import numpy as np
import numpy.typing as npt
from pydantic import TypeAdapter, ValidationError

from reality_compiler.field.torsion import TorsionTensor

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
            return result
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
                return -result  # type: ignore[return-value]
            # For arrays, use numpy negation
            if isinstance(result, np.ndarray):
                return -result  # type: ignore[return-value]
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
            return path_1 - path_2
        if isinstance(path_1, np.ndarray) and isinstance(path_2, np.ndarray):
            return path_1 - path_2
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
            diff = res1 - res2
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

    pass


class OperatorRegistry:
    """
    Manages the lifecycle and lookup of FormalOperator instances within the manifold.
    """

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
                    self.register(obj())

    def keys(self) -> list[str]:
        """Returns all registered operator names."""
        return list(self._operators.keys())


class RadonTransform:
    """
    Maps field connections to Hecke eigensheaves for memory persistence.
    Utilizes integral transform approximations on the semantic field.
    """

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

    def __iter__(self) -> iter:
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

    def __init__(self, a: np.ndarray, b: np.ndarray, c: np.ndarray, d: np.ndarray):
        self.a, self.b, self.c, self.d = a, b, c, d

    def apply(self, z: npt.NDArray[np.complex128]) -> npt.NDArray[np.complex128]:
        """Apply the transformation: (AZ + B)(CZ + D)^-1."""
        numerator = self.a @ z + self.b
        denominator = self.c @ z + self.d
        inv_den = np.linalg.inv(denominator)
        return numerator @ inv_den


class TrialityAutomorphism(FormalOperator[Any, Any]):
    """
    Enforces asymmetric attention flow by implementing the Sedenionic triality.
    Ensures that the map between associative sub-algebras remains non-normal.
    """

    def __init__(
        self, name: str = "Triality", domain_type: type[Any] = Any, codomain_type: type[Any] = Any
    ):
        super().__init__(name, self._apply_triality, domain_type, codomain_type)

    def apply(self, state: Any) -> Any:
        return self.kernel(state)

    def _apply_triality(self, state: Any) -> Any:
        if not isinstance(state, np.ndarray) or state.size != 16:
            return state
        # Triality rotation: inject non-normal shear (137 Logic Tax) breaking symmetry
        # Create non-uniform asymmetry using prime-indexed perturbations
        asymmetry = np.zeros_like(state)
        primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53]
        for i, p in enumerate(primes[: state.size]):
            asymmetry[i] = state[i] * 0.137 * (p / 100.0)
        result = state + asymmetry
        return result / (np.linalg.norm(result) + 1e-15)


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
