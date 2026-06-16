from typing import Any

import numpy as np

from reality_compiler.field.torsion import TorsionTensor


def macmahon_bps_count(delta_field: np.ndarray, max_terms: int = 10) -> np.ndarray:
    r"""
    Proper implementation of the MacMahon infinite product expansion potential.
    The potential V = ln M(q) = \sum_{n=1}^\infty -n * ln(1-q^n) represents the
    generating function for Donaldson-Thomas (DT) invariants.
    """
    if delta_field.size == 0:
        return np.zeros_like(delta_field)

    q = np.exp(-np.abs(delta_field))

    # Vectorized implementation using broadcasting for the infinite product expansion
    n = np.arange(1, max_terms + 1)
    qn = np.power(q[:, np.newaxis], n)
    term_potential = -n * np.log1p(-qn + 1e-18)
    return np.sum(term_potential, axis=1)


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
    **kwargs: Any,
) -> float:
    """
    Compute the Lagrangian of Development (L_D) using MacMahon bound state logic.
    Properly normalized for numerical stability.
    """
    if delta_field.size == 0:
        return 0.0

    # Jacobi Scar penalty from Torsion Tensor
    scar_penalty = torsion_tensor.magnitude

    # Gradient kinetic term
    grad_delta = np.gradient(delta_field)
    kinetic = (alpha + eta * scar_penalty) * np.sum(np.square(grad_delta))

    # Re-entry/recursive coupling
    reentry = beta * np.sum(delta_field * np.roll(delta_field, 1))

    # Proper MacMahon BPS bound state potential
    crystalline_potential = macmahon_bps_count(delta_field, max_terms)
    collapse = gamma * np.sum(crystalline_potential)

    # Missing field coupling (Lacunon)
    missing_coupling = theta * np.sum(missing_field * delta_field)

    # Assemble Lagrangian
    l_d = kinetic + reentry + collapse + missing_coupling - annihilation_energy

    # Normalize by field size to prevent unbounded growth
    norm_factor = np.sqrt(len(delta_field)) + 1e-9
    l_d_normalized = float(l_d * pt_symmetry_balance / norm_factor)

    # Clamp to reasonable range for interpretability
    return float(np.clip(l_d_normalized, 0.0, 10000.0))
