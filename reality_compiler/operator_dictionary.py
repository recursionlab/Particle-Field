"""
Operator Dictionary Builder for RealityCompiler.

Generates a centralized dictionary of all formal operators with rich metadata
from the OperatorRegistry and individual operator classes.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from reality_compiler.operator_meta import (
    OPERATOR_DICTIONARY,
    OperatorMeta,
    save_operator_dictionary,
)


def collect_operator_metadata() -> list[OperatorMeta]:
    """Collect metadata from all registered operators and known operator classes."""
    metas = []

    # Collect from OPERATOR_DICTIONARY (already registered via _meta class attributes)
    for meta in OPERATOR_DICTIONARY.operators.values():
        metas.append(meta)

    return metas


def build_operator_dictionary() -> None:
    """Build the operator dictionary by collecting all _meta attributes."""
    # Import all operator modules to trigger _meta registration

    # The _meta class attributes are automatically registered when modules are imported
    # via the register_operator call in operator_meta.py

    print(f"Collected {len(OPERATOR_DICTIONARY.operators)} operators")
    for name in sorted(OPERATOR_DICTIONARY.operators.keys()):
        print(f"  - {name}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Build RealityCompiler operator dictionary")
    parser.add_argument(
        "--output",
        default="operator_dictionary.yaml",
        help="Output file path (YAML or JSON)",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output as JSON instead of YAML",
    )
    args = parser.parse_args()

    # Build the dictionary
    build_operator_dictionary()

    # Validate dependencies
    missing = OPERATOR_DICTIONARY.validate_dependencies()
    if missing:
        print("WARNING: Missing dependencies:", file=sys.stderr)
        for m in missing:
            print(f"  - {m}", file=sys.stderr)

    # Save
    output_path = Path(args.output)
    if args.json:
        import json
        data = {
            "version": OPERATOR_DICTIONARY.version,
            "generated_at": OPERATOR_DICTIONARY.generated_at,
            "operators": OPERATOR_DICTIONARY.to_dict(),
        }
        with open(output_path, "w") as f:
            json.dump(data, f, indent=2)
    else:
        save_operator_dictionary(OPERATOR_DICTIONARY, str(output_path))

    print(f"Operator dictionary saved to {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
