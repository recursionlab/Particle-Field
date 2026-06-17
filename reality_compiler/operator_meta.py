"""
Operator Metadata System for RealityCompiler.

Provides a centralized registry of all formal operators with rich metadata
for documentation, validation, and introspection.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from pydantic import BaseModel, Field


class OperatorMeta(BaseModel):
    """Metadata for a formal operator in the RealityCompiler algebra."""

    name: str = Field(..., description="Unique operator name")
    display_name: str | None = Field(None, description="Human-readable display name")
    domain: str = Field(..., description="Input type/domain signature")
    codomain: str = Field(..., description="Output type/codomain signature")
    description: str = Field("", description="Human-readable description of the operator's purpose")
    category: str = Field(
        "core",
        description="Operator category: core, meta, topological, algebraic, memory, monitoring",
    )
    version: str = Field("0.1.0", description="Operator version")
    author: str = Field("RealityCompiler Team", description="Operator author/maintainer")
    dependencies: list[str] = Field(
        default_factory=list, description="Names of operators this operator depends on"
    )
    aliases: list[str] = Field(
        default_factory=list, description="Alternative names for this operator"
    )
    tags: list[str] = Field(default_factory=list, description="Searchable tags for categorization")
    examples: list[str] = Field(default_factory=list, description="Usage examples")
    mathematical_definition: str | None = Field(None, description="LaTeX mathematical definition")
    stability_notes: str | None = Field(
        None, description="Notes on numerical stability and constraints"
    )

    model_config = {
        "extra": "allow",
        "json_schema_extra": {
            "example": {
                "name": "Alpha",
                "display_name": "Kinetic Meta-Parameter α",
                "domain": "float",
                "codomain": "float",
                "description": "Kinetic energy coefficient in the Lagrangian formulation",
                "category": "meta",
                "version": "0.1.0",
                "author": "RealityCompiler Team",
                "dependencies": [],
                "aliases": ["α", "kinetic"],
                "tags": ["meta-parameter", "lagrangian", "kinetic"],
                "examples": ["alpha_op.apply(1.0) -> 0.05"],
                "mathematical_definition": "\\alpha \\in \\mathbb{R}^+",
                "stability_notes": "Must be positive for convex Lagrangian",
            }
        },
    }


def register_operator(meta: OperatorMeta) -> None:
    """Register an operator in the global dictionary."""
    OPERATOR_DICTIONARY.add(meta)


def auto_register(cls) -> type:
    """Decorator to auto-register an operator class with _meta attribute."""
    if hasattr(cls, "_meta") and isinstance(cls._meta, OperatorMeta):
        register_operator(cls._meta)
    return cls


@dataclass
class OperatorDictionary:
    """Centralized registry of all operator metadata."""

    operators: dict[str, OperatorMeta] = field(default_factory=dict)
    version: str = "0.1.0"
    generated_at: str = ""

    def add(self, meta: OperatorMeta) -> None:
        """Add an operator to the dictionary."""
        self.operators[meta.name] = meta

    def get(self, name: str) -> OperatorMeta | None:
        """Retrieve operator metadata by name."""
        return self.operators.get(name)

    def remove(self, name: str) -> bool:
        """Remove an operator from the dictionary."""
        if name in self.operators:
            del self.operators[name]
            return True
        return False

    def list_names(self) -> list[str]:
        """Return all registered operator names."""
        return list(self.operators.keys())

    def list_by_category(self, category: str) -> list[OperatorMeta]:
        """Return all operators in a given category."""
        return [op for op in self.operators.values() if op.category == category]

    def list_by_tag(self, tag: str) -> list[OperatorMeta]:
        """Return all operators with a given tag."""
        return [op for op in self.operators.values() if tag in op.tags]

    def validate_dependencies(self) -> list[str]:
        """Check that all declared dependencies exist in the dictionary."""
        missing = []
        for op in self.operators.values():
            for dep in op.dependencies:
                if dep not in self.operators:
                    missing.append(f"{op.name} -> {dep}")
        return missing

    def to_dict(self) -> dict[str, dict[str, Any]]:
        """Serialize to dictionary for YAML/JSON export."""
        return {name: op.model_dump() for name, op in self.operators.items()}


# Global operator dictionary instance
OPERATOR_DICTIONARY = OperatorDictionary()


def register_operator(meta: OperatorMeta) -> None:
    """Convenience function to register an operator globally."""
    OPERATOR_DICTIONARY.add(meta)


def get_operator(name: str) -> OperatorMeta | None:
    """Get operator metadata by name."""
    return OPERATOR_DICTIONARY.get(name)


def list_operators() -> list[str]:
    """List all registered operator names."""
    return OPERATOR_DICTIONARY.list_names()


def load_operator_dictionary(path: str) -> OperatorDictionary:
    """Load operator dictionary from YAML/JSON file."""
    import json
    from pathlib import Path

    import yaml

    path_obj = Path(path)
    if path_obj.suffix in (".yaml", ".yml"):
        with open(path_obj) as f:
            data = yaml.safe_load(f)
    elif path_obj.suffix == ".json":
        with open(path_obj) as f:
            data = json.load(f)
    else:
        raise ValueError("Unsupported file format. Use .yaml, .yml, or .json")

    dict_obj = OperatorDictionary()
    for name, meta_dict in data.get("operators", {}).items():
        dict_obj.add(OperatorMeta(**meta_dict))
    return dict_obj


def save_operator_dictionary(dict_obj: OperatorDictionary, path: str) -> None:
    """Save operator dictionary to YAML/JSON file."""
    import json
    from pathlib import Path

    import yaml

    path_obj = Path(path)
    data = {
        "version": dict_obj.version,
        "generated_at": dict_obj.generated_at,
        "operators": dict_obj.to_dict(),
    }

    if path_obj.suffix in (".yaml", ".yml"):
        with open(path_obj, "w") as f:
            yaml.dump(data, f, default_flow_style=False, sort_keys=False)
    elif path_obj.suffix == ".json":
        with open(path_obj, "w") as f:
            json.dump(data, f, indent=2)
    else:
        raise ValueError("Unsupported file format. Use .yaml, .yml, or .json")
