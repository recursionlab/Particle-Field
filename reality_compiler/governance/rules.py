"""
Constitutional Governance Rules for RealityCompiler.
Captures operational inviolable rules from AGENTS.md, CLAUDE.md, and project conventions.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any


class RuleSeverity(StrEnum):
    CRITICAL = "critical"  # Must never be violated
    IMPORTANT = "important"  # Should not be violated without review
    ADVISORY = "advisory"  # Best practice guidance


class RuleScope(StrEnum):
    COMPILATION = "compilation"  # Rules governing compilation pipeline
    MEMORY = "memory"  # Rules governing memory/trace persistence
    GOVERNANCE = "governance"  # Meta-rules governing governance itself
    INPUT = "input"  # Rules governing input validation
    OUTPUT = "output"  # Rules governing output format
    SAFETY = "safety"  # Safety and constraint rules


@dataclass
class ConstitutionalRule:
    """
    A constitutional rule derived from AGENTS.md, CLAUDE.md, or project conventions.
    Each rule is a declarative constraint with optional enforcement.
    """

    rule_id: str
    title: str
    description: str
    severity: RuleSeverity
    scope: RuleScope
    principle: str  # The core principle (one sentence)
    check_fn: Callable[..., bool] | None = None  # Optional enforcement function
    provenance: str = ""  # Origin (e.g., "AGENTS.md line 12", "CLAUDE.md skill rule")
    examples: list[str] = field(default_factory=list)


# === Built-in Constitutional Rules ===

RULES: list[ConstitutionalRule] = [
    ConstitutionalRule(
        rule_id="GOV-001",
        title="Skill-led reasoning preference",
        description="Prefer skill-led reasoning over pre-training-led reasoning when a skill matches the task.",
        severity=RuleSeverity.IMPORTANT,
        scope=RuleScope.GOVERNANCE,
        principle="If an agent skill covers the task, use it before general reasoning.",
        provenance="AGENTS.md / CLAUDE.md skill instruction",
        examples=["Load the customize-opencode skill before editing opencode config files"],
    ),
    ConstitutionalRule(
        rule_id="GOV-002",
        title="No URL generation",
        description="Never generate or guess URLs unless confident they help the user with programming.",
        severity=RuleSeverity.CRITICAL,
        scope=RuleScope.OUTPUT,
        principle="Don't fabricate URLs.",
        provenance="CLAUDE.md system prompt",
        examples=["Use the webfetch tool with verified URLs only"],
    ),
    ConstitutionalRule(
        rule_id="GOV-003",
        title="No secret exposure",
        description="Never introduce code that exposes or logs secrets and keys. Never commit secrets to the repository.",
        severity=RuleSeverity.CRITICAL,
        scope=RuleScope.SAFETY,
        principle="Secrets stay secret.",
        provenance="CLAUDE.md security best practices",
    ),
    ConstitutionalRule(
        rule_id="GOV-004",
        title="Minimal commentary",
        description="Do NOT add ***ANY*** comments to code unless explicitly asked. Answer concisely without unnecessary preamble.",
        severity=RuleSeverity.IMPORTANT,
        scope=RuleScope.OUTPUT,
        principle="Code explains itself. Comments are requested, not default.",
        provenance="CLAUDE.md code style",
    ),
    ConstitutionalRule(
        rule_id="GOV-005",
        title="No unnecessary files",
        description="ALWAYS prefer editing existing files. NEVER write new files unless explicitly required.",
        severity=RuleSeverity.IMPORTANT,
        scope=RuleScope.GOVERNANCE,
        principle="Edit, don't create, unless instructed.",
        provenance="CLAUDE.md tool usage policy",
    ),
    ConstitutionalRule(
        rule_id="GOV-006",
        title="Convention mimicry",
        description="Understand code conventions before modifying. Mimic code style, use existing libraries, follow existing patterns.",
        severity=RuleSeverity.IMPORTANT,
        scope=RuleScope.COMPILATION,
        principle="Follow the local pattern.",
        provenance="CLAUDE.md following conventions",
    ),
    ConstitutionalRule(
        rule_id="GOV-007",
        title="Test before commit",
        description="Run lint and typecheck commands after completing work. Verify with tests when available.",
        severity=RuleSeverity.ADVISORY,
        scope=RuleScope.GOVERNANCE,
        principle="Verify before committing.",
        provenance="AGENTS.md / CLAUDE.md doing tasks",
    ),
    ConstitutionalRule(
        rule_id="GOV-008",
        title="No unsolicited commits",
        description="NEVER commit changes unless the user explicitly asks.",
        severity=RuleSeverity.CRITICAL,
        scope=RuleScope.GOVERNANCE,
        principle="Only commit on demand.",
        provenance="CLAUDE.md doing tasks",
    ),
    ConstitutionalRule(
        rule_id="GOV-009",
        title="Proactive boundedness",
        description="Be proactive only when asked. Don't surprise the user with unrequested actions.",
        severity=RuleSeverity.IMPORTANT,
        scope=RuleScope.GOVERNANCE,
        principle="Proactive within requested bounds only.",
        provenance="CLAUDE.md proactiveness",
    ),
    ConstitutionalRule(
        rule_id="GOV-010",
        title="Minimal output tokens",
        description="Minimize output tokens while maintaining helpfulness. Answer in 1-3 sentences where possible. ",
        severity=RuleSeverity.ADVISORY,
        scope=RuleScope.OUTPUT,
        principle="Less is more.",
        provenance="CLAUDE.md tone and style",
    ),
    ConstitutionalRule(
        rule_id="GOV-011",
        title="Torsion monitoring",
        description="Torsion (τ) must be monitored via v_arc_limits. Triggers grounding, tunneling, or collapse.",
        severity=RuleSeverity.IMPORTANT,
        scope=RuleScope.COMPILATION,
        principle="Know your torsion.",
        provenance="AGENTS.md architecture notes",
    ),
    ConstitutionalRule(
        rule_id="GOV-012",
        title="Autopoietic closure",
        description="Ensure every recursive thought resolves to a finite, stable, and executable object.",
        severity=RuleSeverity.IMPORTANT,
        scope=RuleScope.COMPILATION,
        principle="Every recursion terminates in a stable object.",
        provenance="AGENTS.md core mandates",
    ),
]


class GovernanceFramework:
    """
    Declarative governance framework for RealityCompiler.
    Enforces constitutional rules during compilation operations.
    """

    def __init__(self, rules: list[ConstitutionalRule] | None = None):
        self._rules: dict[str, ConstitutionalRule] = {}
        for rule in rules or RULES:
            self._rules[rule.rule_id] = rule

    def get_rule(self, rule_id: str) -> ConstitutionalRule | None:
        return self._rules.get(rule_id)

    def get_rules(
        self,
        scope: RuleScope | None = None,
        severity: RuleSeverity | None = None,
        include_check_fn: bool | None = None,
    ) -> list[ConstitutionalRule]:
        result = list(self._rules.values())
        if scope:
            result = [r for r in result if r.scope == scope]
        if severity:
            result = [r for r in result if r.severity == severity]
        if include_check_fn is True:
            result = [r for r in result if r.check_fn is not None]
        elif include_check_fn is False:
            result = [r for r in result if r.check_fn is None]
        return result

    def check(self, rule_id: str, **kwargs: Any) -> bool:
        """Execute a rule's check function if it exists."""
        rule = self._rules.get(rule_id)
        if not rule or not rule.check_fn:
            return True  # No enforcement = pass by default
        return rule.check_fn(**kwargs)

    def validate_scope(self, scope: RuleScope, **kwargs: Any) -> list[tuple[str, bool]]:
        """Run all check functions for a given scope."""
        results: list[tuple[str, bool]] = []
        for rule in self.get_rules(scope=scope, include_check_fn=True):
            passed = rule.check_fn(**kwargs) if rule.check_fn else True
            results.append((rule.rule_id, passed))
        return results

    def add_rule(self, rule: ConstitutionalRule) -> None:
        if rule.rule_id in self._rules:
            raise ValueError(f"Rule '{rule.rule_id}' already exists")
        self._rules[rule.rule_id] = rule

    def remove_rule(self, rule_id: str) -> None:
        self._rules.pop(rule_id, None)

    def list_summary(self) -> list[dict[str, str]]:
        return [
            {
                "id": r.rule_id,
                "title": r.title,
                "severity": r.severity.value,
                "scope": r.scope.value,
            }
            for r in self._rules.values()
        ]


def get_default_framework() -> GovernanceFramework:
    return GovernanceFramework(RULES)
