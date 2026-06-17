"""
Unit tests for reality_compiler.operators.governor module.

Tests compute_controllability and deformed_euler_recurrence functions.
"""

import numpy as np
import pytest
from hypothesis import given
from hypothesis import strategies as st

from reality_compiler.operators.governor import (
    compute_controllability,
    deformed_euler_recurrence,
)


@pytest.mark.unit
class TestComputeControllability:
    """Tests for compute_controllability function."""

    def test_empty_field(self):
        """Test with empty field array."""
        field = np.array([])
        j_fluid, h_cryst = compute_controllability(field)
        assert j_fluid == 0.0
        assert h_cryst == 0.0

    def test_single_element_field(self):
        """Test with single element field."""
        field = np.array([5.0])
        j_fluid, h_cryst = compute_controllability(field)
        assert j_fluid == 0.0  # std of single element is 0
        assert h_cryst == 5.0

    def test_constant_field(self):
        """Test with constant field (no fluidity)."""
        field = np.full(100, 3.0)
        j_fluid, h_cryst = compute_controllability(field)
        assert j_fluid == 0.0
        assert h_cryst == 3.0

    def test_varied_field(self):
        """Test with varied field values."""
        field = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
        j_fluid, h_cryst = compute_controllability(field)
        assert j_fluid > 0.0
        assert h_cryst == 3.0  # mean of 1..5

    def test_negative_field(self):
        """Test with negative field values."""
        field = np.array([-5.0, -3.0, -1.0, 1.0, 3.0, 5.0])
        j_fluid, h_cryst = compute_controllability(field)
        assert j_fluid > 0.0
        assert h_cryst == 0.0  # symmetric around zero

    def test_random_field(self):
        """Test with random field."""
        np.random.seed(42)
        field = np.random.randn(1000)
        j_fluid, h_cryst = compute_controllability(field)
        assert j_fluid > 0.0
        assert abs(h_cryst) < 0.2  # close to zero for standard normal


@pytest.mark.unit
class TestDeformedEulerRecurrence:
    """Tests for deformed_euler_recurrence function."""

    def test_empty_lacunon_charges(self):
        """Test with empty lacunon charges."""
        score = 1.0
        result = deformed_euler_recurrence(score, [])
        assert result == score

    def test_zero_lacunon_charges(self):
        """Test with zero lacunon charges."""
        score = 2.0
        result = deformed_euler_recurrence(score, [0.0, 0.0, 0.0])
        assert result == score

    def test_positive_lacunon_charges(self):
        """Test with positive lacunon charges."""
        score = 1.0
        charges = [1.0, 2.0, 3.0]
        result = deformed_euler_recurrence(score, charges)
        assert result > score  # deformation adds to score

    def test_negative_lacunon_charges(self):
        """Test with negative lacunon charges."""
        score = 1.0
        charges = [-1.0, -2.0, -3.0]
        result = deformed_euler_recurrence(score, charges)
        assert result < score  # deformation subtracts from score

    def test_mixed_lacunon_charges(self):
        """Test with mixed positive and negative charges."""
        score = 1.0
        charges = [1.0, -1.0, 2.0, -2.0]
        result = deformed_euler_recurrence(score, charges)
        # sum is 0, so deformation should be 0
        assert abs(result - score) < 1e-10


@pytest.mark.property
class TestGovernorPropertyTests:
    """Property-based tests using Hypothesis."""

    @given(
        st.lists(st.floats(min_value=-10, max_value=10, allow_nan=False), min_size=1, max_size=100)
    )
    def test_controllability_returns_floats(self, field_data):
        """compute_controllability should always return two floats."""
        field = np.array(field_data)
        j_fluid, h_cryst = compute_controllability(field)
        assert isinstance(j_fluid, float)
        assert isinstance(h_cryst, float)

    @given(
        st.lists(st.floats(min_value=-10, max_value=10, allow_nan=False), min_size=1, max_size=100)
    )
    def test_j_fluid_non_negative(self, field_data):
        """J-fluidity (std) should always be non-negative."""
        field = np.array(field_data)
        j_fluid, _ = compute_controllability(field)
        assert j_fluid >= 0.0

    @given(
        st.floats(min_value=-100, max_value=100, allow_nan=False),
        st.lists(st.floats(min_value=-10, max_value=10, allow_nan=False), min_size=0, max_size=20),
    )
    def test_deformed_euler_recurrence_preserves_sign_for_zero_charges(self, score, charges):
        """If all charges are zero, score should be unchanged."""
        if all(c == 0.0 for c in charges):
            result = deformed_euler_recurrence(score, charges)
            assert abs(result - score) < 1e-10

    @given(
        st.floats(min_value=0.1, max_value=10, allow_nan=False),
        st.lists(st.floats(min_value=0.1, max_value=10, allow_nan=False), min_size=1, max_size=10),
    )
    def test_deformed_euler_recurrence_positive_charges_increase_score(self, score, charges):
        """Positive charges should increase the score."""
        result = deformed_euler_recurrence(score, charges)
        assert result > score

    @given(
        st.floats(min_value=-10, max_value=-0.1, allow_nan=False),
        st.lists(
            st.floats(min_value=-10, max_value=-0.1, allow_nan=False), min_size=1, max_size=10
        ),
    )
    def test_deformed_euler_recurrence_negative_charges_effect(self, score, charges):
        """Negative charges with negative score: deformation makes result less negative."""
        result = deformed_euler_recurrence(score, charges)
        # When score < 0 and charges < 0:
        # deformation = sum(charges)/len < 0
        # result = score * (1 + deformation * 0.1)
        # Since deformation is negative, (1 + deformation * 0.1) < 1
        # For negative score, multiplying by < 1 makes it less negative (closer to zero)
        assert result > score  # Less negative (closer to zero)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
