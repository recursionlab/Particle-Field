"""
JSON serialization helpers for RealityCompiler.

These utilities provide one shared path for converting compiler state, events,
Pydantic models, NumPy values, dataclasses, and nested dictionaries into stable
JSON-compatible structures.
"""

from __future__ import annotations

import json
from dataclasses import asdict, is_dataclass
from datetime import date, datetime
from enum import Enum
from pathlib import Path
from typing import TYPE_CHECKING, Any, cast

import numpy as np

from reality_compiler.types import JSONValue

if TYPE_CHECKING:
    pass


class RealityJSONEncoder(json.JSONEncoder):
    """Custom JSON encoder for RealityCompiler types."""

    def default(self, value: Any) -> Any:
        if type(value).__name__ == "CompileResult" and hasattr(value, "to_legacy_dict"):
            return to_jsonable(value.to_legacy_dict())
        if hasattr(value, "model_dump"):
            return to_jsonable(value.model_dump(mode="json"))
        if hasattr(value, "__dict__"):
            return to_jsonable(value.__dict__)
        return super().default(value)


def to_jsonable(value: Any) -> JSONValue:
    """Convert arbitrary nested values into JSON-compatible values."""
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, Enum):
        return cast(JSONValue, value.value)
    if is_dataclass(value) and not isinstance(value, type):
        return to_jsonable(asdict(value))
    if hasattr(value, "model_dump"):
        return to_jsonable(value.model_dump(mode="json"))
    if hasattr(value, "__dict__"):
        return to_jsonable(value.__dict__)
    if isinstance(value, np.generic):
        return to_jsonable(value.item())
    if isinstance(value, np.ndarray):
        return to_jsonable(value.tolist())
    if isinstance(value, dict):
        return {str(key): to_jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [to_jsonable(item) for item in value]
    return str(value)


def serialize_value(value: Any) -> JSONValue:
    """Convenience function for serializing any value to JSON-compatible format."""
    return to_jsonable(value)


def dumps_json(value: Any, *, indent: int | None = None) -> str:
    """Serialize a value as UTF-8 JSON after JSON-safe conversion."""
    return json.dumps(to_jsonable(value), ensure_ascii=False, indent=indent, cls=RealityJSONEncoder)


def load_json(path: str | Path) -> Any:
    """Load JSON from disk."""
    with Path(path).open(encoding="utf-8") as handle:
        return json.load(handle)


def loads_json(json_str: str) -> Any:
    """Parse a JSON string."""
    return json.loads(json_str)


def save_json(path: str | Path, value: Any, *, indent: int | None = None) -> None:
    """Write JSON to disk after JSON-safe conversion."""
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        json.dump(to_jsonable(value), handle, ensure_ascii=False, indent=indent)
