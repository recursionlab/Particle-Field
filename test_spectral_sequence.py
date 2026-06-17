import numpy as np
import pytest
from halira_kernel.spectral_sequence import FilteredSpectralSequence

try:
    from sage.all import SimplicialComplex, Matrix, ZZ
    HAS_SAGE = True
except ImportError:
    HAS_SAGE = False

@pytest.mark.skipif(not HAS_SAGE, reason="SageMath substrate not detected")
def test_filtered_spectral_sequence_init():
    K0 = SimplicialComplex([[]])
    K1 = SimplicialComplex([[0]])
    filtration = [K0, K1]
    ss = FilteredSpectralSequence(filtration)
    assert ss.N == 1

@pytest.mark.skipif(not HAS_SAGE, reason="SageMath substrate not detected")
def test_compute_E0_page_simple():
    K0 = SimplicialComplex([[]])
    K1 = SimplicialComplex([[0]])
    filtration = [K0, K1]
    ss = FilteredSpectralSequence(filtration)
    E0 = ss.compute_E0_page()
    assert (0,0) in E0 # C_0(K_0, K_-1)
    assert E0[(0,0)][0] == 1 # Rank of C_0(K_0) is 1 (one vertex)

@pytest.mark.skipif(not HAS_SAGE, reason="SageMath substrate not detected")
def test_compute_E1_page_simple():
    K0 = SimplicialComplex([[]])
    K1 = SimplicialComplex([[0]])
    filtration = [K0, K1]
    ss = FilteredSpectralSequence(filtration)
    ss.compute_E0_page() # E0 must be computed first
    E1 = ss.compute_E1_page()
    assert (0,0) in E1 # H_0(K_0, K_-1)
    assert E1[(0,0)][0] == 1 # Rank of H_0(K_0) is 1 (one connected component)