import numpy as np
from typing import Any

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
    torsion_tensor: TorsionTensor,
    alpha: float,
    beta: float,
    gamma: float,
    theta: float,
    eta: float,
    pt_symmetry_balance: float = 1.0,
    max_terms: int = 4,
    annihilation_energy: float = 0.0,
    **kwargs: Any
) -> float:
    """
    Compute the Lagrangian of Development (L_D) using MacMahon bound state logic.
    
    Args:
        delta_field: Distinction field (Δ-Space)
        missing_field: Missing field (Λ)
        torsion_tensor: TorsionTensor representing semantic shear
        alpha: Kinetic cost of distinction
        beta: Potential for recursive self-modeling
        gamma: Stability/truth-collapse pressure
        theta: Gradient/Lacunon coupling
        eta: Curvature sensitivity
        pt_symmetry_balance: PT-Symmetry damping gain
        max_terms: Maximum terms for MacMahon approximation
        annihilation_energy: Penalty for zero-divisor contradictions (Jacobi Scar)
            
    Returns:
        Lagrangian score as float
    """
    # The 'Jacobi Scar' penalty derived from the Torsion Tensor components
    scar_penalty = torsion_tensor.magnitude # Use magnitude for scalar scar_penalty

    grad_delta = np.gradient(delta_field)
    kinetic = (alpha + eta * scar_penalty) * np.sum(np.square(grad_delta))
    
    reentry = beta * np.sum(delta_field * np.roll(delta_field, 1))

    # Simplified MacMahon potential (using first few terms)
    q = np.clip(delta_field, 0.01, 0.99) # Ensure q is within (0,1) for log
    crystalline_potential = np.sum([-n * np.log(1 - q**n + 1e-15) for n in range(1, max_terms + 1)], axis=0)
    
    collapse = gamma * np.sum(crystalline_potential)
    missing_coupling = theta * np.sum(missing_field * delta_field)
    
    L_D = kinetic + reentry + collapse + missing_coupling - annihilation_energy
    return float(L_D * pt_symmetry_balance)