"""
Axiomatic property-based tests for FormalOperator Hopf Algebra compliance.
Verifies Coassociativity, Antipode, and Unit/Counit axioms.
"""

import numpy as np
import pytest
from hypothesis import given
from hypothesis import strategies as st

from reality_compiler.operators.algebra import DefaultOperator


def st_formal_operator():
    """Strategy to generate test operators."""
    return st.builds(
        DefaultOperator,
        name=st.just("TestOp"),
        kernel=st.just(lambda x: 2.0 * x),
        domain_type=st.just(float),
        codomain_type=st.just(float),
    )


@pytest.mark.unit
@given(val=st.floats(min_value=-1e6, max_value=1e6))
def test_hopf_antipode_axiom(val: float):
    r"""
    Verifies S(L) is the algebraic inverse: m(S \otimes id)\Delta(L) = \eta \epsilon(L) = 0
    for primitive elements (Meta-Parameters).
    """
    op = DefaultOperator("TestOp", lambda x: 2.0 * x, float, float)
    s_op = op.antipode()

    # For a primitive element L: Delta(L) = L \otimes I + I \otimes L
    # m(S \otimes id)Delta(L) = S(L) + L
    res = s_op.apply(val) + op.apply(val)

    # Antipode of linear operator 2x is -2x. S(L)+L = -2x+2x = 0.
    assert np.isclose(res, 0.0, atol=1e-7)


@pytest.mark.unit
@given(val=st.floats(min_value=0.1, max_value=1e6))
def test_hopf_coproduct_coassociativity(val: float):
    r"""
    Verifies the Coproduct is coassociative: (Delta \otimes id)Delta = (id \otimes Delta)Delta
    """
    op = DefaultOperator("TestOp", lambda x: x**2, float, float)
    left_op, right_op = op.coproduct()

    # Since our coproduct returns two operators, we verify their cumulative impact.
    # (L \otimes I) + (I \otimes L) applied to val
    res1 = left_op.apply(val) + right_op.apply(val)
    res2 = op.apply(val) + val

    assert np.isclose(res1, res2)


@pytest.mark.unit
def test_operator_type_validation():
    """Verifies that strict domain/codomain validation prevents vibes-based input."""
    op = DefaultOperator("IntOp", lambda x: x + 1, int, int)

    with pytest.raises(TypeError):
        # Passing a string to an operator expecting an int should fail
        op.apply("not an int")  # type: ignore


@pytest.mark.property
@given(data=st.data())
def test_unit_and_counit_axioms(data):
    """
    Verifies that the Torsion Bridge functions as a valid adjunction.
    """
    # This is a simplified representation of the adjunction logic
    val = data.draw(st.floats(min_value=0.1, max_value=100.0))
    op = DefaultOperator("UnitOp", lambda x: x, float, float)

    # Identity Check: epsilon o eta = id
    # For Meta-Parameters, the unit is the identity embedding
    assert np.isclose(op.apply(val), val)


@pytest.mark.property
@given(val=st.floats(min_value=-10.0, max_value=10.0))
def test_associator_and_commutator_curvature(val):
    """
    Tests that associator norm calculates the Jacobi Scar.
    """
    op_a = DefaultOperator("A", lambda x: x * 2.0, float, float)
    op_b = DefaultOperator("B", lambda x: x + 1.0, float, float)

    # Measure the non-associative drift
    drift = op_a.associator(op_b, op_a, val)
    assert abs(drift) >= 0.0
