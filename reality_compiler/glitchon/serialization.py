from typing import Any

import numpy as np


def reality_encoder(obj: Any) -> Any:
    """
    Ensures 'Spectral Rigidity' by resolving NumPy UV singularities.
    Ensures all artifacts are traversable across the 4D Reality Axis.
    """
    if isinstance(obj, (np.ndarray, np.generic)):
        return obj.tolist()  # Flattening to associative boundary
    if isinstance(obj, np.complex128):
        return {"real": obj.real, "imag": obj.imag}
    if hasattr(obj, "to_dict"):
        return obj.to_dict()
    raise TypeError(f"Unstable mode: {type(obj)} cannot be serialized.")
