"""
Controllability computation - J (Modal/Fluid) and H (Average/Crystallized).
"""

import numpy as np

from reality_compiler.types import FieldArray


def compute_controllability(field: FieldArray) -> tuple[float, float]:
    """
    Calculates J (Modal/Fluid) and H (Average/Crystallized) controllability.
    J: Ability to reach specific goal states (high-frequency variance / novelty).
    H: Overall stability/integration of the manifold (low-frequency coherence / stability).

    Args:
        field: Input field array

    Returns:
        Tuple of (j_score, h_score)
    """
    # Simplification for prototype:
    # J correlates with high-frequency variance (novelty)
    # H correlates with low-frequency coherence (stability)
    fft_vals = np.abs(np.fft.fft(field))
    mid = len(fft_vals) // 2
    j_score = np.mean(fft_vals[mid:]) if mid < len(fft_vals) else 0.0  # High-pass
    h_score = np.mean(fft_vals[:mid]) if mid > 0 else 0.0  # Low-pass
    return float(j_score), float(h_score)
