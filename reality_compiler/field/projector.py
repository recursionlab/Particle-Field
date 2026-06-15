import numpy as np
from reality_compiler.field.lagrangian import macmahon_bps_count

def project_to_bulk(field_1d: np.ndarray, bulk_size: int = 10) -> np.ndarray:
    """
    Projects a 1D Distinction Field into a 3D Crystalline Bulk.
    Uses the MacMahon BPS field to weight the spatial distribution.
    """
    if field_1d.size == 0:
        return np.zeros((bulk_size, bulk_size, bulk_size))

    # Ensure the field is reshaped or tiled to fit the bulk volume
    # We use a vectorized outer product to simulate the "growth" of partitions
    potential = macmahon_bps_count(field_1d, max_terms=2)
    
    # Normalized distribution
    p_norm = potential / (np.sum(potential) + 1e-15)
    
    # Create 3D bulk via spatial resonance
    # Flattened projection for the prototype
    bulk = np.zeros(bulk_size**3)
    indices = np.linspace(0, field_1d.size - 1, bulk.size).astype(int)
    
    bulk = field_1d[indices] * (1.0 + potential[indices])
    
    return bulk.reshape((bulk_size, bulk_size, bulk_size))

def holographic_reduction(bulk: np.ndarray) -> np.ndarray:
    """
    Reduces a 3D Bulk back to a 1D Boundary Field.
    This is the holographic 'Exhale' step.
    """
    if bulk.size == 0:
        return np.array([])

    # The reduction is performed by integrating over the spatial 'Bulk' 
    # coordinates while preserving the boundary information.
    # We sum along the depth axis and then flatten the remaining 2D plane.
    
    # 3D -> 2D (integration over Z)
    plane = np.mean(bulk, axis=2)
    
    # 2D -> 1D (integration over Y)
    boundary = np.mean(plane, axis=1)
    
    # Apply a non-linear stability filter to prevent informational collapse
    # (Simulating the 'Still Whirl' effect)
    boundary = np.tanh(boundary) * np.std(bulk)
    
    return boundary

def analyze_directed_flow(field: np.ndarray) -> tuple[float, bool]:
    """
    Analyzes the Directed Laplacian of the field to identify 'Symmetric Sinks'.
    A sink occurs when the non-normal transport of information vanishes.
    """
    if field.size < 2:
        return 0.0, False
        
    # Construct a simple adjacency representation of the field flow
    # where each element 'attends' to its neighbor
    adj = np.diag(field[:-1], k=1)
    deg = np.diag(np.sum(adj, axis=1))
    laplacian = deg - adj
    
    # Measure anti-symmetry (Directedness)
    # If L - L^T is zero, the knowledge flow is purely symmetric (Sink)
    anti_sym = laplacian - laplacian.T
    asymmetry_norm = float(np.linalg.norm(anti_sym))
    
    # A "Symmetric Sink" occurs when asymmetry falls below a threshold
    is_sink = asymmetry_norm < 1e-4
    
    return asymmetry_norm, is_sink