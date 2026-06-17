"""
Custom exceptions for RealityCompiler.
"""

from typing import Any


class QRFTError(Exception):
    """Base exception for all QRFT-related issues."""

    pass


class ManifoldCollapse(QRFTError):  # noqa: N818
    """Raised when the field fails to reach a fixed point or hits a structural singularity."""

    def __init__(self, message: str, context: dict[str, Any]):
        super().__init__(message)
        self.context = context


RecursiveCollapse = ManifoldCollapse  # Alias for backward compatibility


class GlitchonError(QRFTError):
    """Raised when a Glitchon fold transition fails."""

    pass


class TopologicalError(QRFTError):
    """Raised when topological invariants are violated."""

    pass


class ConfigurationError(QRFTError):
    """Raised when configuration is invalid."""

    pass
