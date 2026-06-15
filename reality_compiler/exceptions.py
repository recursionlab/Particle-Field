"""
Custom exceptions for RealityCompiler.
"""

from typing import Any


class QRFTError(Exception):
    """Base exception for all QRFT-related issues."""

    pass


class RecursiveCollapse(QRFTError):  # noqa: N818
    """Raised when the semantic field fails to reach a fixed point or hits a terminal gap."""

    def __init__(self, message: str, context: dict[str, Any]):
        super().__init__(message)
        self.context = context


class GlitchonError(QRFTError):
    """Raised when a Glitchon fold transition fails."""

    pass


class TopologicalError(QRFTError):
    """Raised when topological invariants are violated."""

    pass


class ConfigurationError(QRFTError):
    """Raised when configuration is invalid."""

    pass
