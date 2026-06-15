"""Algebra plugin package."""

from reality_compiler.plugins.algebra import (
    AlgebraPlugin,
    AlgebraPluginRegistry,
    IdentityAlgebraPlugin,
    PluginRegistration,
    create_default_registry,
)

__all__ = [
    "AlgebraPlugin",
    "AlgebraPluginRegistry",
    "IdentityAlgebraPlugin",
    "PluginRegistration",
    "create_default_registry",
]
