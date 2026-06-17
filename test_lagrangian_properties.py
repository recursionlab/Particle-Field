import numpy as np
import pytest
from hypothesis import given
from hypothesis import strategies as st
from hypothesis.extra.numpy import arrays

from reality_compiler.compiler import RealityCompiler
from reality_compiler.config import RealityCompilerConfig
from reality_compiler.types import TorsionTensor


# Strategy for 1D fields
def field_strategy(min_size=2, max_size=100):
    return arrays(
        dtype=np.float64,
        shape=st.integers(min_value=min_size, max_value=max_size),
        elements=st.floats(min_value=-1e6, max_value=1e6, allow_nan=False, allow_infinity=False),
    )


@pytest.mark.property
@given(
    delta_field=field_strategy(),
    missing_field=field_strategy(),
    torsion_val=st.floats(min_value=0.0, max_value=100.0),
)
def test_lagrangian_output_integrity(delta_field, missing_field, torsion_val):
    """Verify that the Lagrangian calculation always produces a finite float."""
    config = RealityCompilerConfig()
    compiler = RealityCompiler(config)

    # Ensure fields are same length (as expected by gradient/sum operations)
    min_len = min(len(delta_field), len(missing_field))
    delta = delta_field[:min_len]
    missing = missing_field[:min_len]

    # Create TorsionTensor (identity scaled by torsion_val)
    torsion = TorsionTensor(matrix=np.eye(2) * torsion_val)

    l_d = compiler.compute_lagrangian(delta, missing, torsion)

    assert isinstance(l_d, float)
    assert np.isfinite(l_d)


@pytest.mark.property
@given(
    field=field_strategy(min_size=10, max_size=20), alpha=st.floats(min_value=0.0, max_value=10.0)
)
def test_lagrangian_monotonicity_with_alpha(field, alpha):
    """Verify that increasing alpha (kinetic cost) generally increases the Lagrangian score."""
    config = RealityCompilerConfig(alpha_val=alpha)
    compiler = RealityCompiler(config)

    torsion = TorsionTensor.create_identity(2)
    missing = np.zeros_like(field)

    l_d_low = compiler.compute_lagrangian(field, missing, torsion)

    # Increase alpha component manually in the operator
    compiler.alpha_op.kernel = lambda s: (alpha + 10.0) * s
    l_d_high = compiler.compute_lagrangian(field, missing, torsion)

    assert l_d_high >= l_d_low - 1e-7
