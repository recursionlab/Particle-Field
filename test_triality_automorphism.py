"""
Unit tests for TrialityAutomorphism symmetry-breaking properties.
Tests the formal 137 Logic Tax implementation as a non-normal shear on the Sedenion manifold.
"""

import sys

sys.path.insert(0, r"d:\CODEX\Particle Field")

import numpy as np
import pytest

# Import directly to avoid circular imports
from reality_compiler.operators.algebra import TrialityAutomorphism


class TestTrialityAutomorphism:
    """Test suite for TrialityAutomorphism symmetry-breaking properties."""

    def test_shear_matrix_non_normality(self):
        """Verify the shear matrix is non-normal (AA^T != A^T A)."""
        triality = TrialityAutomorphism()
        verification = triality.verify_non_normality()

        assert verification["is_non_normal"], "Shear matrix should be non-normal"
        assert verification["commutator_norm"] > 1e-10, "Commutator norm should be positive"
        assert verification["logic_tax"] == 137.0
        assert verification["shear_magnitude"] == 0.137

    def test_shear_matrix_structure(self):
        """Verify the shear matrix has correct structure."""
        triality = TrialityAutomorphism()
        shear = triality.get_shear_matrix()

        assert shear.shape == (16, 16)
        # Diagonal should have Logic Tax scaling
        for i in range(16):
            assert shear[i, i] > 1.0, f"Diagonal element {i} should be > 1.0"
        # Upper triangular should have non-zero shear components
        upper_tri_sum = np.sum(np.abs(np.triu(shear, k=1)))
        assert upper_tri_sum > 0, "Upper triangular should have shear components"
        # Lower triangular should be zero (strictly upper triangular nilpotent part)
        lower_tri_sum = np.sum(np.abs(np.tril(shear, k=-1)))
        assert lower_tri_sum == 0, "Lower triangular should be zero for nilpotent shear"

    def test_triality_subalgebra_projections(self):
        """Verify the three 8D associative subalgebra projections."""
        triality = TrialityAutomorphism()
        projections = triality.get_triality_subalgebra_projections()

        assert "subalgebra_1" in projections
        assert "subalgebra_2" in projections
        assert "subalgebra_3" in projections

        # Each projection should be 16x16
        for name, proj in projections.items():
            assert proj.shape == (16, 16), f"{name} should be 16x16"
            # Should be idempotent (projection property)
            assert np.allclose(proj @ proj, proj), f"{name} should be idempotent"

        # Subalgebra 1: indices 0-7
        P1 = projections["subalgebra_1"]
        assert np.allclose(P1[:8, :8], np.eye(8))
        assert np.allclose(P1[8:, :], 0)

        # Subalgebra 2: indices 8-15
        P2 = projections["subalgebra_2"]
        assert np.allclose(P2[8:, 8:], np.eye(8))
        assert np.allclose(P2[:8, :], 0)

        # Subalgebra 3: triality-rotated (diagonal embedding of both octonions)
        P3 = projections["subalgebra_3"]
        for i in range(8):
            assert P3[i, i] == 0.5
            assert P3[i, i + 8] == 0.5
            assert P3[i + 8, i] == 0.5
            assert P3[i + 8, i + 8] == 0.5

    def test_apply_16d_sedenion(self):
        """Test application to 16D Sedenion vector."""
        triality = TrialityAutomorphism()
        state = np.ones(16)
        result = triality.apply(state)

        assert result.shape == (16,)
        # Should be normalized
        assert abs(np.linalg.norm(result) - 1.0) < 1e-10
        # Should not be identical to input (symmetry broken)
        assert not np.allclose(result, state / np.linalg.norm(state))

    def test_apply_32d_trigintaduonion(self):
        """Test application to 32D Trigintaduonion vector."""
        triality = TrialityAutomorphism()
        state = np.ones(32)
        result = triality.apply(state)

        assert result.shape == (32,)
        # Should be normalized
        assert abs(np.linalg.norm(result) - 1.0) < 1e-10

    def test_apply_non_array_input(self):
        """Test that non-array inputs are returned unchanged."""
        triality = TrialityAutomorphism()
        assert triality.apply("string") == "string"
        assert triality.apply(42) == 42
        assert triality.apply([1, 2, 3]) == [1, 2, 3]

    def test_apply_wrong_size_array(self):
        """Test that wrong-size arrays are returned unchanged."""
        triality = TrialityAutomorphism()
        state = np.ones(8)  # Not 16 or 32
        result = triality.apply(state)
        assert np.array_equal(result, state)

    def test_symmetry_breaking_measure(self):
        """Quantify the symmetry breaking between subalgebras."""
        triality = TrialityAutomorphism()
        projections = triality.get_triality_subalgebra_projections()
        shear = triality.get_shear_matrix()

        # Measure how shear mixes the subalgebras
        mixing_measures = {}
        for name, proj in projections.items():
            # Project shear into subalgebra
            projected = proj @ shear @ proj
            # Measure off-diagonal components (mixing)
            off_diag = projected - np.diag(np.diag(projected))
            mixing_measures[name] = float(np.linalg.norm(off_diag))

        # All subalgebras should experience mixing (symmetry breaking)
        for name, measure in mixing_measures.items():
            assert measure > 0, f"{name} should experience symmetry breaking"

        # Total mixing should be significant
        total_mixing = sum(mixing_measures.values())
        assert total_mixing > 0.1, "Total symmetry breaking should be measurable"

    def test_logic_tax_parameterization(self):
        """Test that Logic Tax parameter affects shear magnitude."""
        triality_low = TrialityAutomorphism(logic_tax=100.0, shear_magnitude=0.1)
        triality_high = TrialityAutomorphism(logic_tax=200.0, shear_magnitude=0.2)

        shear_low = triality_low.get_shear_matrix()
        shear_high = triality_high.get_shear_matrix()

        # Higher shear magnitude should produce larger off-diagonal elements
        off_diag_low = np.sum(np.abs(np.triu(shear_low, k=1)))
        off_diag_high = np.sum(np.abs(np.triu(shear_high, k=1)))

        assert off_diag_high > off_diag_low, "Higher shear magnitude should increase mixing"

    def test_cyclic_triality_rotation(self):
        """Test the cyclic component that rotates between subalgebras."""
        triality = TrialityAutomorphism()
        shear = triality.get_shear_matrix()

        # Check cyclic connections: 0-7 -> 8-15
        cyclic_sum = 0
        for i in range(8):
            j = (i + 8) % 16
            cyclic_sum += abs(shear[i, j])

        assert cyclic_sum > 0, "Cyclic triality rotation should be present"

    def test_nilpotent_shear_property(self):
        """Test that the strictly upper-triangular part is nilpotent."""
        triality = TrialityAutomorphism()
        shear = triality.get_shear_matrix()

        # Extract strictly upper triangular part
        N = np.triu(shear, k=1)

        # For a 16x16 strictly upper triangular matrix, N^16 = 0
        N_power = np.linalg.matrix_power(N, 16)
        assert np.allclose(N_power, 0), "Strictly upper triangular part should be nilpotent"

        # But lower powers should be non-zero (non-trivial nilpotent)
        N_power_8 = np.linalg.matrix_power(N, 8)
        assert not np.allclose(N_power_8, 0), "Nilpotent index should be > 8"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
