"""
Möbius Registry Property Tests - Hermiticity Verification Under Extreme Rotations

Tests that the MöbiusRegistry.rotate() operation preserves Hermiticity
of TorsionTensor matrices across a range of rotation angles, including
extreme values that stress the numerical stability.
"""

import numpy as np
import pytest
from reality_compiler.operators.algebra import MöbiusRegistry
from reality_compiler.field.torsion import TorsionTensor


def create_random_hermitian_matrix(dim: int) -> np.ndarray:
    """Create a random Hermitian matrix for testing."""
    # Create random complex matrix
    A = np.random.randn(dim, dim) + 1j * np.random.randn(dim, dim)
    # Make it Hermitian: H = (A + A^H) / 2
    H = (A + A.conj().T) / 2
    return H


def is_hermitian(matrix: np.ndarray, atol: float = 1e-10) -> bool:
    """Check if a matrix is Hermitian within tolerance."""
    return np.allclose(matrix, matrix.conj().T, atol=atol)


class TestMobiusRegistryHermiticity:
    """Test suite for MöbiusRegistry Hermiticity preservation."""
    
    def test_hermiticity_preserved_small_angles(self):
        """Test that small rotations preserve Hermiticity."""
        registry = MöbiusRegistry(dimension=4)
        
        # Create a Hermitian tensor
        hermitian_matrix = create_random_hermitian_matrix(4)
        tensor = TorsionTensor(matrix=hermitian_matrix.real)  # Use real part for TorsionTensor
        registry.register("test_tensor", tensor)
        
        # Test small angles
        for angle in [0.001, 0.01, 0.1, 0.5]:
            rotated = registry.rotate("test_tensor", angle)
            assert is_hermitian(rotated.matrix), f"Hermiticity broken at angle {angle}"
    
    def test_hermiticity_preserved_large_angles(self):
        """Test that large rotations preserve Hermiticity."""
        registry = MöbiusRegistry(dimension=4)
        
        hermitian_matrix = create_random_hermitian_matrix(4)
        tensor = TorsionTensor(matrix=hermitian_matrix.real)
        registry.register("test_tensor", tensor)
        
        # Test large angles including multiples of pi
        for angle in [np.pi/4, np.pi/2, np.pi, 2*np.pi, 5*np.pi, 10*np.pi]:
            rotated = registry.rotate("test_tensor", angle)
            assert is_hermitian(rotated.matrix), f"Hermiticity broken at angle {angle}"
    
    def test_hermiticity_preserved_extreme_angles(self):
        """Test extreme rotation angles that stress numerical stability."""
        registry = MöbiusRegistry(dimension=4)
        
        hermitian_matrix = create_random_hermitian_matrix(4)
        tensor = TorsionTensor(matrix=hermitian_matrix.real)
        registry.register("test_tensor", tensor)
        
        # Extreme angles
        for angle in [100*np.pi, 1000*np.pi, 1e4, 1e6]:
            rotated = registry.rotate("test_tensor", angle)
            assert is_hermitian(rotated.matrix), f"Hermiticity broken at extreme angle {angle}"
    
    def test_hermiticity_preserved_negative_angles(self):
        """Test that negative rotations preserve Hermiticity."""
        registry = MöbiusRegistry(dimension=4)
        
        hermitian_matrix = create_random_hermitian_matrix(4)
        tensor = TorsionTensor(matrix=hermitian_matrix.real)
        registry.register("test_tensor", tensor)
        
        for angle in [-0.1, -np.pi/4, -np.pi, -2*np.pi, -10*np.pi]:
            rotated = registry.rotate("test_tensor", angle)
            assert is_hermitian(rotated.matrix), f"Hermiticity broken at negative angle {angle}"
    
    def test_hermiticity_preserved_high_dimension(self):
        """Test Hermiticity preservation in higher dimensions."""
        for dim in [8, 16, 32]:
            registry = MöbiusRegistry(dimension=dim)
            
            hermitian_matrix = create_random_hermitian_matrix(dim)
            tensor = TorsionTensor(matrix=hermitian_matrix.real)
            registry.register("test_tensor", tensor)
            
            # Test a range of angles
            for angle in [0.1, np.pi/4, np.pi, 10*np.pi]:
                rotated = registry.rotate("test_tensor", angle)
                assert is_hermitian(rotated.matrix), f"Hermiticity broken at dim={dim}, angle={angle}"
    
    def test_hermiticity_preserved_multiple_rotations(self):
        """Test that sequential rotations preserve Hermiticity."""
        registry = MöbiusRegistry(dimension=4)
        
        hermitian_matrix = create_random_hermitian_matrix(4)
        tensor = TorsionTensor(matrix=hermitian_matrix.real)
        registry.register("test_tensor", tensor)
        
        # Apply multiple sequential rotations
        angles = [0.1, 0.5, 1.0, 2.0, 5.0]
        for angle in angles:
            rotated = registry.rotate("test_tensor", angle)
            assert is_hermitian(rotated.matrix), f"Hermiticity broken after sequential rotation {angle}"
    
    def test_hermiticity_preserved_near_singular(self):
        """Test Hermiticity with near-singular matrices."""
        registry = MöbiusRegistry(dimension=4)
        
        # Create a near-singular Hermitian matrix
        hermitian_matrix = create_random_hermitian_matrix(4)
        # Make it near-singular by setting one eigenvalue very small
        eigvals, eigvecs = np.linalg.eigh(hermitian_matrix)
        eigvals[0] = 1e-12
        near_singular = eigvecs @ np.diag(eigvals) @ eigvecs.conj().T
        
        tensor = TorsionTensor(matrix=near_singular.real)
        registry.register("test_tensor", tensor)
        
        for angle in [0.1, np.pi/4, np.pi]:
            rotated = registry.rotate("test_tensor", angle)
            assert is_hermitian(rotated.matrix), f"Hermiticity broken for near-singular at angle {angle}"
    
    def test_trace_preserved(self):
        """Test that trace is preserved under rotation (unitary similarity)."""
        registry = MöbiusRegistry(dimension=4)
        
        hermitian_matrix = create_random_hermitian_matrix(4)
        tensor = TorsionTensor(matrix=hermitian_matrix.real)
        registry.register("test_tensor", tensor)
        
        original_trace = np.trace(tensor.matrix)
        
        for angle in [0.1, np.pi/4, np.pi, 10*np.pi]:
            rotated = registry.rotate("test_tensor", angle)
            rotated_trace = np.trace(rotated.matrix)
            assert np.isclose(original_trace, rotated_trace, rtol=1e-10), \
                f"Trace not preserved at angle {angle}: {original_trace} vs {rotated_trace}"
    
    def test_eigenvalues_preserved(self):
        """Test that eigenvalues are preserved under rotation (unitary similarity)."""
        registry = MöbiusRegistry(dimension=4)
        
        hermitian_matrix = create_random_hermitian_matrix(4)
        tensor = TorsionTensor(matrix=hermitian_matrix.real)
        registry.register("test_tensor", tensor)
        
        original_eigvals = np.sort(np.linalg.eigvals(tensor.matrix))
        
        for angle in [0.1, np.pi/4, np.pi, 10*np.pi]:
            rotated = registry.rotate("test_tensor", angle)
            rotated_eigvals = np.sort(np.linalg.eigvals(rotated.matrix))
            assert np.allclose(original_eigvals, rotated_eigvals, rtol=1e-10), \
                f"Eigenvalues not preserved at angle {angle}"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])