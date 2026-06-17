import numpy as np
import pytest
from halira_kernel.cocycle_generators import CohomologyGeneratorExtractor

def test_build_rips():
    pc = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0]])
    extractor = CohomologyGeneratorExtractor(pc, max_edge_length=1.5)
    st = extractor.build_rips()
    assert st is not None
    assert st.num_simplices() > 0

def test_extract_cocycles():
    pc = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]) # Square
    extractor = CohomologyGeneratorExtractor(pc, max_edge_length=1.1) # Connects edges of square
    cocycles = extractor.extract_cocycles()
    # Expect 1 H1 cocycle for the square loop
    assert len(cocycles) >= 1 
    assert len(cocycles[0][2]) > 0 # Cocycle map should not be empty

def test_cocycle_to_minimal_cycle():
    pc = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]) # Square
    extractor = CohomologyGeneratorExtractor(pc, max_edge_length=1.1)
    cocycles = extractor.extract_cocycles()
    
    if cocycles:
        cocycle_map = cocycles[0][2]
        cycle_edges = extractor.cocycle_to_minimal_cycle(cocycle_map)
        assert len(cycle_edges) >= 4 # A square has 4 edges
        # Check if it forms a cycle (sum of degrees is even)
        degrees = {}
        for u, v, _ in cycle_edges:
            degrees[u] = degrees.get(u, 0) + 1
            degrees[v] = degrees.get(v, 0) + 1
        for d in degrees.values():
            assert d % 2 == 0

def test_edges_to_loop():
    edges = [(0, 1, 1.0), (1, 2, 1.0), (2, 0, 1.0)] # Triangle
    extractor = CohomologyGeneratorExtractor(np.array([[0,0],[1,0],[0,1]]))
    loop = extractor.edges_to_loop(edges)
    assert loop == [0, 1, 2, 0] or loop == [0, 2, 1, 0] # Order might vary

def test_get_generators():
    pc = np.array([[0.0, 0.0], [1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]) # Square
    extractor = CohomologyGeneratorExtractor(pc, max_edge_length=1.1)
    generators = extractor.get_generators()
    assert len(generators) >= 1
    assert 'loop' in generators[0]
