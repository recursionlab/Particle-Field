from typing import Any

from reality_compiler.operator_meta import OperatorMeta, register_operator


class LacunonSignature:
    """Identity carrier for 'Missing' informational gaps."""

    _meta = OperatorMeta(
        name="LacunonSignature",
        display_name="Lacunon Signature",
        domain="int, float",
        codomain="LacunonSignature",
        description="Identity carrier for 'Missing' informational gaps (gap_size, torsion_weight)",
        category="meta",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["lacunon", "missing_gap"],
        tags=["meta", "lacunon", "gap", "identity"],
        examples=["LacunonSignature(gap_size=5, torsion_weight=0.3)"],
        mathematical_definition=None,
        stability_notes="Gap size should be integer; torsion weight is float"
    )

    def __init__(self, gap_size: int, torsion_weight: float):
        self.gap_size = gap_size
        self.torsion_weight = torsion_weight


def evaluate_determinacy(val: Any, context: str) -> Any:
    """
    Implementation of the Law of Missing.
    If val is None or Empty, returns a Lacunon excitation to seed the next recursion.
    """
    if val is None or (isinstance(val, str) and not val.strip()):
        return {"type": "Lacunon", "id": context, "torsion_contribution": 1.0}
    return val


evaluate_determinacy._meta = OperatorMeta(
    name="evaluate_determinacy",
    display_name="Evaluate Determinacy",
    domain="Any, str",
    codomain="Any | LacunonSignature",
    description="Implements the Law of Missing: returns Lacunon excitation for None/empty values",
    category="meta",
    version="0.0.1.0",
    author="RealityCompiler Team",
    dependencies=["LacunonSignature"],
    aliases=["determinacy", "law_of_missing"],
    tags=["meta", "determinacy", "lacunon"],
    examples=['evaluate_determinacy(None, "test") -> {"type": "Lacunon", ...}'],
    mathematical_definition=None,
    stability_notes="Returns Lacunon for None/empty; passes through other values"
)


def extract_numeric(val: Any) -> float:
    """Safely extracts a numeric score from potentially non-deterministic inputs."""
    if isinstance(val, dict) and val.get("type") == "Lacunon":
        return 0.0
    try:
        return float(val)
    except (TypeError, ValueError):
        return 0.0


extract_numeric._meta = OperatorMeta(
    name="extract_numeric",
    display_name="Extract Numeric",
    domain="Any",
    codomain="float",
    description="Safely extracts numeric score from potentially non-deterministic inputs",
    category="meta",
    version="0.1.0",
    author="RealityCompiler Team",
    dependencies=[],
    aliases=["numeric_extract", "to_float"],
    tags=["meta", "extraction", "numeric"],
    examples=["extract_numeric(1.5) -> 1.5", "extract_numeric({'type': 'Lacunon'}) -> 0.0"],
    mathematical_definition=None,
    stability_notes="Returns 0.0 for unconvertible types"
)


# Register all operators with _meta attribute
register_operator(LacunonSignature._meta)
register_operator(evaluate_determinacy._meta)
register_operator(extract_numeric._meta)
