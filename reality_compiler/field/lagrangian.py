import numpy as np
from typing import Optional
from reality_compiler.field.torsion import TorsionTensor

def macmahon_bps_count(delta_field: np.ndarray, max_terms: int = 10) -> np.ndarray:
    """
    Proper implementation of the MacMahon infinite product expansion potential.
    The potential V = ln M(q) = \sum_{n=1}^\infty -n * ln(1-q^n) represents the
    generating function for Donaldson-Thomas (DT) invariants.
    """
    if delta_field.size == 0:
        return np.zeros_like(delta_field)
    
    q = np.exp(-np.abs(delta_field))
    
    potential = np.zeros_like(q)
    for n in range(1, max_terms + 1):
        # Use log1p for numerical stability: ln(1-x) = log1p(-x)
        # This properly implements the expansion for the generating function of DT invariants
        potential -= n * np.log1p(-np.power(q, n) + 1e-18)
        
    return potential

def compute_lagrangian(
    delta_field: np.ndarray,
    missing_field: np.ndarray,
    torsion_tensor: TorsionTensor, # Explicitly type TorsionTensor
    alpha: float = 0.1,
    beta: float = 0.5,
    gamma: float = 0.8,
    theta: float = 1.0,
    eta: float = 0.3,
    pt_symmetry_balance: float = 1.0,
    max_terms: int = 4,
    annihilation_energy: float = 0.0,
    historical_identity_field: Optional[np.ndarray] = None
) -> float:
    """
    Vectorized calculation of the Lagrangian of Development (ℒᴅ) using 
    Topological Field Theory (TFT) principles.

    V represents the crystalline potential derived from the DT partition function.
    """
    # 1. Kinetic Term: Torsion-Modified Gradient flow
    # L_k = alpha * |grad Delta|^2 + eta * |<grad Delta, T * grad Delta>|
    grad_delta = np.gradient(delta_field)
    dim = torsion_tensor.dimension # Use TorsionTensor's dimension
    g_sub = grad_delta[:dim] # Ensure gradient matches tensor dimension
    
    # Contract the Torsion matrix with the gradient field
    torsion_kinetic_coupling = np.abs(np.vdot(g_sub, torsion_tensor.matrix @ g_sub))
    kinetic = alpha * np.sum(np.square(grad_delta)) + eta * torsion_kinetic_coupling
    
    # 2. Reentry Term (Recursive self-modeling)
    # Biased toward historical identity if provided, otherwise internal roll (shifted field)
    if historical_identity_field is not None and historical_identity_field.size == delta_field.size:
        delta_prev = historical_identity_field
    else:
        delta_prev = np.roll(delta_field, 1)

    d_sub = delta_field[:dim] # Ensure field matches tensor dimension
    dp_sub = delta_prev[:dim] # Ensure previous field matches tensor dimension
    
    torsion_reentry_coupling = np.abs(np.vdot(d_sub, torsion_tensor.matrix @ dp_sub)) # Contract with Torsion matrix
    reentry = beta * np.sum(delta_field * delta_prev) + eta * torsion_reentry_coupling
    
    # 3. Crystalline Potential (MacMahon Logic)
    # L_c = gamma * sum(MacMahon(Delta))
    bps_field = macmahon_bps_count(delta_field, max_terms=max_terms)
    collapse = gamma * np.sum(bps_field)
    
    # 4. Lacunon Coupling (Missingness influence)
    missing_coupling = theta * np.sum(missing_field * delta_field)
    
    # 5. PT-Symmetric Balancing & Sedenion Penalty
    # Incorporate Annihilation Energy from Sedenion analysis
    l_d = (kinetic + reentry + collapse + missing_coupling) * pt_symmetry_balance
    
    # Penalize non-associative annihilation
    l_d += annihilation_energy * eta
    
    return float(l_d)