"""
Plugin interface for optional algebra backends.

The default compiler remains self-contained. This module provides a stable
extension point for future algebra plugins without coupling the core pipeline to
external packages.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol, runtime_checkable

import numpy as np
from numpy.typing import NDArray


@runtime_checkable
class AlgebraPlugin(Protocol):
    """Minimal contract for optional algebra plugins."""

    name: str

    def transform(self, matrix: NDArray[np.float64]) -> NDArray[np.float64]:
        """Return a transformed matrix."""

    def invariants(self, matrix: NDArray[np.float64]) -> dict[str, float]:
        """Return scalar invariants for monitoring."""


@dataclass(frozen=True)
class PluginRegistration:
    """Registered algebra plugin metadata."""

    name: str
    plugin: AlgebraPlugin


class AlgebraPluginRegistry:
    """Registry for optional algebra plugins."""

    def __init__(self) -> None:
        self._plugins: dict[str, AlgebraPlugin] = {}

    def register(self, plugin: AlgebraPlugin) -> None:
        if not plugin.name:
            raise ValueError("Algebra plugin name must not be empty")
        if plugin.name in self._plugins:
            raise ValueError(f"Algebra plugin '{plugin.name}' is already registered")
        self._plugins[plugin.name] = plugin

    def get(self, name: str) -> AlgebraPlugin | None:
        return self._plugins.get(name)

    def names(self) -> tuple[str, ...]:
        return tuple(sorted(self._plugins))

    def transform(self, name: str, matrix: NDArray[np.float64]) -> NDArray[np.float64]:
        plugin = self.get(name)
        if plugin is None:
            raise KeyError(
                f"Unknown algebra plugin '{name}'. Available plugins: {', '.join(self.names())}"
            )
        return plugin.transform(matrix)

    def invariants(self, name: str, matrix: NDArray[np.float64]) -> dict[str, float]:
        plugin = self.get(name)
        if plugin is None:
            raise KeyError(
                f"Unknown algebra plugin '{name}'. Available plugins: {', '.join(self.names())}"
            )
        return plugin.invariants(matrix)


class IdentityAlgebraPlugin:
    """Safe no-op plugin used by tests and as the default registry baseline."""

    name = "identity"

    def transform(self, matrix: NDArray[np.float64]) -> NDArray[np.float64]:
        return np.array(matrix, dtype=float, copy=True)

    def invariants(self, matrix: NDArray[np.float64]) -> dict[str, float]:
        return {
            "frobenius_norm": float(np.linalg.norm(matrix)),
            "spectral_radius": float(
                max(np.abs(np.linalg.eigvals(matrix))) if matrix.size else 0.0
            ),
            "trace": float(np.trace(matrix)),
        }


def create_default_registry() -> AlgebraPluginRegistry:
    """Create a registry containing only the safe identity plugin."""
    registry = AlgebraPluginRegistry()
    registry.register(IdentityAlgebraPlugin())
    return registry
