# RealityCompiler Algebra Plugin Guide

This guide documents the optional algebra plugin interface in `reality_compiler.plugins.algebra`.

## Purpose

The core RealityCompiler package is self-contained. The algebra plugin registry exists so advanced users can attach experimental algebra backends without coupling the core pipeline to optional dependencies.

## Minimal Plugin Contract

A plugin must expose:

- `name`: a non-empty unique registry name.
- `transform(matrix)`: returns a transformed numeric matrix.
- `invariants(matrix)`: returns scalar diagnostics.

```python
from typing import Protocol
import numpy as np
from numpy.typing import NDArray

class AlgebraPlugin(Protocol):
    name: str

    def transform(self, matrix: NDArray[np.float64]) -> NDArray[np.float64]:
        ...

    def invariants(self, matrix: NDArray[np.float64]) -> dict[str, float]:
        ...
```

## Built-In Identity Plugin

The default registry contains `IdentityAlgebraPlugin`.

It is intentionally safe:

- Returns a copy of the input matrix.
- Reports basic invariants:
  - Frobenius norm.
  - Spectral radius.
  - Trace.

## Registry Usage

```python
from reality_compiler.plugins.algebra import (
    AlgebraPluginRegistry,
    IdentityAlgebraPlugin,
)

registry = AlgebraPluginRegistry()
registry.register(IdentityAlgebraPlugin())

plugin = registry.get("identity")
assert plugin is not None

matrix = __import__("numpy").array([[1.0, 0.0], [0.0, 2.0]])
transformed = registry.transform("identity", matrix)
invariants = registry.invariants("identity", matrix)
```

## Registration Rules

The registry enforces:

- Plugin names cannot be empty.
- Duplicate names are rejected.
- Unknown plugin names raise `KeyError` with available names.

## Recommended Plugin Behavior

A plugin should be:

- Deterministic.
- Side-effect free.
- JSON-serializable through its invariants.
- Safe on empty matrices.
- Explicit about unsupported matrix shapes.
- Designed to fail loudly rather than silently corrupting the field.

## Testing Checklist

Before registering a plugin in production:

- [ ] `transform()` returns an array with the expected shape.
- [ ] `invariants()` returns only scalar floats.
- [ ] The plugin handles empty matrices.
- [ ] The plugin handles NaN/Infinity according to your intended policy.
- [ ] The plugin has deterministic output for fixed input.
- [ ] The plugin is covered by unit tests.
