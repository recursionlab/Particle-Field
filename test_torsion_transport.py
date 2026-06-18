import numpy as np
import pytest
from halira_kernel.torsion_transport import (
    antisym_matrix,
    homology_torsion,
    loop_torsion,
    smith_normal_form_torsion,
    transport_matrix,
)
from halira_kernel.utils.env import HAS_SAGE


def test_antisym_matrix():
    d1 = np.array([1.0, 0.0])
    d2 = np.array([0.0, 1.0])
    A = antisym_matrix(d1, d2)
    assert np.allclose(A, np.array([[0.0, 0.5], [-0.5, 0.0]]))

def test_transport_matrix_identity():
    v_i = np.array([0.0, 0.0])
    v_j = np.array([0.0, 0.0])
    T = transport_matrix(v_i, v_j)
    assert np.allclose(T, np.eye(2))

def test_loop_torsion_no_torsion():
    embeddings = np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]])
    loop = [0, 1, 2, 3, 0] # Square loop
    torsion = loop_torsion(loop, embeddings, alpha=0.0) # No alpha, no rotation
    assert np.isclose(torsion, 0.0)

@pytest.mark.skipif(not HAS_SAGE, reason="SageMath substrate not detected")
def test_smith_normal_form_torsion():
    from sage.all import ZZ, Matrix
    # Example matrix with torsion (Z/2Z)
    M = Matrix(ZZ, [[2, 0], [0, 0]])
    rank, torsion = smith_normal_form_torsion(M)
    assert rank == 1
    assert torsion == [2]

    M2 = Matrix(ZZ, [[1, 0], [0, 1]])
    rank2, torsion2 = smith_normal_form_torsion(M2)
    assert rank2 == 2
    assert torsion2 == []

@pytest.mark.skipif(not HAS_SAGE, reason="SageMath substrate not detected")
def test_homology_torsion_simple():
    from sage.all import ZZ, Matrix
    # H0 of a point: Z
    b0 = Matrix(ZZ, 0, 1) # d_0: C_0 -> C_-1 (empty)
    b1 = Matrix(ZZ, 1, 0) # d_1: C_1 -> C_0 (empty)
    rank, torsion = homology_torsion(b0, b1)
    assert rank == 1
    assert torsion == []
