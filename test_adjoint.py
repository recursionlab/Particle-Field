"""
Unit tests for reality_compiler.operators.adjoint module.

Tests AdjointMonitor, SpectralGapMonitor, and related functionality.
"""

import numpy as np
import pytest
from hypothesis import given
from hypothesis import strategies as st

from reality_compiler.operators.adjoint import AdjointMonitor, SpectralGapMonitor


@pytest.mark.unit
class TestAdjointMonitor:
    """Tests for AdjointMonitor class."""

    def test_calculate_reconstruction_gap_stable_field(self):
        """Test reconstruction gap calculation with a stable field."""
        # Create a well-conditioned matrix representing a stable field
        stable_field = np.eye(4) * 2.0 + np.random.randn(4, 4) * 0.1
        gap = AdjointMonitor.calculate_reconstruction_gap(None, stable_field)
        assert isinstance(gap, float)
        assert gap >= 0.0

    def test_calculate_reconstruction_gap_unstable_field(self):
        """Test reconstruction gap calculation with an ill-conditioned field."""
        # Create a nearly singular matrix
        unstable_field = np.array(
            [
                [1.0, 0.999, 0.0, 0.0],
                [0.999, 1.0, 0.0, 0.0],
                [0.0, 0.0, 1e-10, 0.0],
                [0.0, 0.0, 0.0, 1.0],
            ]
        )
        gap = AdjointMonitor.calculate_reconstruction_gap(None, unstable_field)
        assert isinstance(gap, float)
        assert gap >= 0.0

    def test_calculate_reconstruction_gap_empty_field(self):
        """Test reconstruction gap with empty field."""
        empty_field = np.array([])
        gap = AdjointMonitor.calculate_reconstruction_gap(None, empty_field)
        assert gap >= 0.0  # Implementation returns 1.0 for empty

    def test_calculate_reconstruction_gap_none_field(self):
        """Test reconstruction gap with None field."""
        gap = AdjointMonitor.calculate_reconstruction_gap(None, None)
        assert gap >= 0.0

    def test_verify_becks_tripleability_stable(self):
        """Test Beck's tripleability verification with stable field."""
        stable_field = np.eye(3) * 2.0
        result = AdjointMonitor.verify_becks_tripleability(None, stable_field)
        assert isinstance(result, bool)

    def test_verify_becks_tripleability_unstable(self):
        """Test Beck's tripleability verification with unstable field."""
        unstable_field = np.array([[1e-10, 0], [0, 1e-10]])
        result = AdjointMonitor.verify_becks_tripleability(None, unstable_field)
        assert isinstance(result, bool)

    def test_track_maslov_index_no_crossings(self):
        """Test Maslov index tracking with no zero crossings."""
        spectral_flow = [1.0, 0.8, 0.6, 0.4, 0.2]
        index = AdjointMonitor.track_maslov_index(spectral_flow)
        assert index == 0

    def test_track_maslov_index_with_crossings(self):
        """Test Maslov index tracking with zero crossings."""
        spectral_flow = [1.0, -0.5, -0.2, 0.5, -0.3]
        index = AdjointMonitor.track_maslov_index(spectral_flow, zero_crossing_threshold=1e-3)
        assert index > 0
        assert isinstance(index, int)

    def test_track_maslov_index_empty(self):
        """Test Maslov index with empty list."""
        index = AdjointMonitor.track_maslov_index([])
        assert index == 0

    def test_track_maslov_index_single(self):
        """Test Maslov index with single value."""
        index = AdjointMonitor.track_maslov_index([1.0])
        assert index == 0


@pytest.mark.unit
class TestSpectralGapMonitor:
    """Tests for SpectralGapMonitor class."""

    def test_analyze_spectral_health_empty_matrix(self):
        """Test spectral health analysis with empty matrix."""
        matrix = np.array([])
        result = SpectralGapMonitor.analyze_spectral_health(matrix)
        assert result["status"] == "EMPTY"
        assert result["spectral_gap"] == 0.0
        assert result["condition_number"] == 1.0

    def test_analyze_spectral_health_well_conditioned(self):
        """Test spectral health with well-conditioned matrix."""
        matrix = np.eye(4) * 5.0
        result = SpectralGapMonitor.analyze_spectral_health(matrix)
        assert result["status"] in ("HEALTHY", "CAUTION")
        assert result["condition_number"] >= 0.99  # Allow floating point
        assert result["spectral_gap"] >= 0.0

    def test_analyze_spectral_health_ill_conditioned(self):
        """Test spectral health with ill-conditioned matrix."""
        matrix = np.array(
            [
                [1.0, 0.9999],
                [0.9999, 1.0],
            ]
        )
        result = SpectralGapMonitor.analyze_spectral_health(matrix)
        assert result["status"] in ("HEALTHY", "CAUTION", "NEAR_SINGULAR", "CRITICAL_GHOST_SECTOR")
        assert result["condition_number"] > 1.0

    def test_analyze_spectral_health_singular(self):
        """Test spectral health with singular matrix."""
        matrix = np.array(
            [
                [1.0, 1.0],
                [1.0, 1.0],
            ]
        )
        result = SpectralGapMonitor.analyze_spectral_health(matrix)
        assert result["status"] in ("NEAR_SINGULAR", "CRITICAL_GHOST_SECTOR", "CRITICAL")
        assert result["condition_number"] > 1e6


@pytest.mark.property
class TestAdjointMonitorPropertyTests:
    """Property-based tests using Hypothesis."""

    @given(
        st.lists(st.floats(min_value=-10, max_value=10, allow_nan=False), min_size=2, max_size=20)
    )
    def test_maslov_index_bounds(self, spectral_flow):
        """Maslov index should be non-negative and bounded by list length."""
        index = AdjointMonitor.track_maslov_index(spectral_flow)
        assert index >= 0
        assert index <= len(spectral_flow)

    @given(st.integers(min_value=2, max_value=8))
    def test_spectral_gap_non_negative(self, dim):
        """Spectral gap should be non-negative for random matrices."""
        matrix = np.random.randn(dim, dim)
        result = SpectralGapMonitor.analyze_spectral_health(matrix)
        assert result["spectral_gap"] >= 0.0
        assert result["condition_number"] >= 1.0

    @given(st.lists(st.floats(min_value=-5, max_value=5, allow_nan=False), min_size=3, max_size=10))
    def test_maslov_index_monotonic(self, base_flow):
        """Adding more crossings should not decrease Maslov index."""
        base_index = AdjointMonitor.track_maslov_index(base_flow)
        # Add a zero crossing
        extended_flow = base_flow + [base_flow[-1] * -1.5]
        extended_index = AdjointMonitor.track_maslov_index(extended_flow)
        assert extended_index >= base_index


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
