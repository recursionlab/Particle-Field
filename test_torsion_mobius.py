"""
Property-based tests for TorsionTensor and MöbiusRegistry.
Verifies Hermitian invariance and correct rotational behavior.
"""

import numpy as np
import pytest
from hypothesis import given
from hypothesis import strategies as st
from hypothesis.extra import numpy as st_numpy

from reality_compiler.field.torsion import TorsionTensor
from reality_compiler.operators.algebra import MöbiusRegistry

# --- Strategies for TorsionTensor ---


@st.composite
def st_square_matrix(draw, min_dim=2, max_dim=5):
    """Generates a square NumPy array of floats."""
    dim = draw(st.integers(min_value=min_dim, max_value=max_dim))
    elements = st_numpy.arrays(
        dtype=np.float64,
        shape=(dim, dim),
        elements=st.floats(min_value=-1e3, max_value=1e3, allow_nan=False, allow_infinity=False),
    )
    return draw(elements)


@st.composite
def st_hermitian_matrix(draw, min_dim=2, max_dim=5):
    """Generates a Hermitian (symmetric for real) matrix."""
    matrix = draw(st_square_matrix(min_dim, max_dim))
    # Ensure symmetry for real matrices to be Hermitian
    return (matrix + matrix.T) / 2


@st.composite
def st_torsion_tensor(draw, min_dim=2, max_dim=5):
    """Generates a valid TorsionTensor instance."""
    matrix = draw(st_hermitian_matrix(min_dim, max_dim))
    return TorsionTensor(matrix=matrix)


# --- Tests for TorsionTensor ---


@pytest.mark.property
@given(tensor=st_torsion_tensor())
def test_torsion_tensor_hermiticity_on_creation(tensor: TorsionTensor):
    """Verify that a TorsionTensor is always Hermitian after creation."""
    assert np.allclose(tensor.matrix, tensor.matrix.conj().T, atol=1e-7)


@pytest.mark.property
@given(tensor=st_torsion_tensor(), new_matrix=st_hermitian_matrix())
def test_torsion_tensor_hermiticity_on_update(tensor: TorsionTensor, new_matrix: np.ndarray):
    """Verify that updating a TorsionTensor with a non-Hermitian matrix raises an error."""
    # Ensure new_matrix has compatible dimensions
    if new_matrix.shape != tensor.matrix.shape:
        new_matrix = st_hermitian_matrix(
            min_dim=tensor.dimension, max_dim=tensor.dimension
        ).example()

    # Introduce a slight asymmetry to test validation
    asymmetric_matrix = new_matrix + np.random.rand(*new_matrix.shape) * 1e-6
    if not np.allclose(asymmetric_matrix, asymmetric_matrix.conj().T, atol=1e-7):
        with pytest.raises(
            ValueError, match="Manifold Violation: TorsionTensor must be Hermitian."
        ):
            tensor.matrix = asymmetric_matrix
    else:
        # If by chance it's still Hermitian, it should pass
        tensor.matrix = asymmetric_matrix
        assert np.allclose(tensor.matrix, tensor.matrix.conj().T, atol=1e-7)


# --- Tests for MöbiusRegistry ---


@pytest.mark.property
@given(
    dimension=st.integers(min_value=2, max_value=5),
    angle=st.floats(
        min_value=-2 * np.pi, max_value=2 * np.pi, allow_nan=False, allow_infinity=False
    ),
)
def test_mobius_registry_rotation_preserves_hermiticity(dimension: int, angle: float):
    """Verify that MöbiusRegistry.rotate preserves the Hermiticity of the TorsionTensor."""
    registry = MöbiusRegistry(dimension=dimension)

    # Create an initial Hermitian TorsionTensor
    initial_matrix = st_hermitian_matrix(min_dim=dimension, max_dim=dimension).example()
    initial_tensor = TorsionTensor(matrix=initial_matrix)
    registry.register("test_tensor", initial_tensor)

    # Perform rotation
    rotated_tensor = registry.rotate("test_tensor", angle)

    # Check if the rotated tensor is still Hermitian
    assert np.allclose(rotated_tensor.matrix, rotated_tensor.matrix.conj().T, atol=1e-7)

    # Verify it's not just the same matrix (unless angle is 0 or 2pi)
    if not np.isclose(angle % (2 * np.pi), 0.0, atol=1e-7):
        assert not np.allclose(initial_tensor.matrix, rotated_tensor.matrix, atol=1e-7)


@pytest.mark.property
@given(
    dimension=st.integers(min_value=2, max_value=10),
    angles=st.lists(st.floats(min_value=-100, max_value=100), min_size=1, max_size=20),
)
def test_mobius_registry_cumulative_rotation_hermiticity(dimension: int, angles: list[float]):
    """Ensures that a sequence of relational rotations under pressure maintains Hermiticity."""
    registry = MöbiusRegistry(dimension=dimension)
    t = TorsionTensor(matrix=np.eye(dimension))
    registry.register("pressure_test", t)
    for a in angles:
        t = registry.rotate("pressure_test", a)
        assert np.allclose(t.matrix, t.matrix.conj().T, atol=1e-7)
