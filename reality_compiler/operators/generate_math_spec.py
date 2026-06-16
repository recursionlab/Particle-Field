"""
Auto-generator for math_spec.md.
Parses docstrings and schemas of all registered operators.
"""

from pathlib import Path

from reality_compiler.operators.algebra import OperatorRegistry


def generate() -> None:
    registry = OperatorRegistry()
    registry.discover_operators()

    spec_lines = [
        "# RealityCompiler Mathematical Specification",
        "\nThis document is auto-generated from the codebase's algebraic signatures.\n",
        "## Formal Operators\n",
    ]

    for op_name in sorted(registry.keys()):
        op = registry.get(op_name)
        if not op:
            continue

        spec_lines.append(f"### {op.name}")
        spec_lines.append(f"- **Domain**: `{op.domain_type}`")
        spec_lines.append(f"- **Codomain**: `{op.codomain_type}`")

        doc = getattr(op, "__doc__", "No documentation provided.")
        spec_lines.append(f"\n{doc.strip()}\n")

    Path("math_spec.md").write_text("\n".join(spec_lines))


if __name__ == "__main__":
    generate()
