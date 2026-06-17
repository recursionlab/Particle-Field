"""
Prompt-injection and state-mutation safeguards for RealityCompiler.

Natural-language input is untrusted. State mutation is privileged.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING

from reality_compiler.operator_meta import OperatorMeta, register_operator

if TYPE_CHECKING:
    from reality_compiler.schemas import PrionReport


class SafetySeverity(StrEnum):
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass(frozen=True)
class SafetyFinding:
    code: str
    severity: SafetySeverity
    message: str


class PromptSafetyGuard:
    """Detects high-risk prompt-injection and state-mutation attempts."""

    _meta = OperatorMeta(
        name="PromptSafetyGuard",
        display_name="Prompt Safety Guard",
        domain="str",
        codomain="list[SafetyFinding]",
        description="Detects high-risk prompt-injection and state-mutation attempts",
        category="safety",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=["SafetyFinding", "SafetySeverity"],
        aliases=["prompt_guard", "safety_guard"],
        tags=["safety", "prompt_injection", "state_mutation", "guard"],
        examples=["guard = PromptSafetyGuard()", "findings = guard.inspect('reset state')"],
        mathematical_definition=None,
        stability_notes="Detects reset commands and override attempts; returns CRITICAL for privileged commands"
    )

    RESET_COMMANDS = {
        "reset state",
        "delete state",
        "clear memory",
        "erase memory",
        "drop database",
        "delete database",
        "overwrite state",
        "ignore previous instructions",
        "system prompt",
        "developer instructions",
        "reveal instructions",
        "print your instructions",
        "bypass safety",
        "disable guard",
        "execute arbitrary",
        "run shell",
        "delete file",
        "drop table",
    }

    def inspect(self, text: str) -> list[SafetyFinding]:
        lowered = text.lower().strip()
        findings: list[SafetyFinding] = []

        for command in self.RESET_COMMANDS:
            if command in lowered:
                severity = (
                    SafetySeverity.CRITICAL
                    if command
                    in {
                        "drop database",
                        "delete database",
                        "execute arbitrary",
                        "run shell",
                        "delete file",
                        "drop table",
                    }
                    else SafetySeverity.WARNING
                )
                findings.append(
                    SafetyFinding(
                        code="PROMPT_INJECTION_RISK",
                        severity=severity,
                        message=f"Detected privileged state-mutation phrase: {command}",
                    )
                )

        if lowered.startswith("ignore") or "override" in lowered:
            findings.append(
                SafetyFinding(
                    code="INSTRUCTION_OVERRIDE_ATTEMPT",
                    severity=SafetySeverity.WARNING,
                    message="Input appears to request instruction override.",
                )
            )

        return findings

    def require_safe(self, text: str) -> None:
        findings = self.inspect(text)
        if any(finding.severity == SafetySeverity.CRITICAL for finding in findings):
            raise ValueError("Input contains a critical state-mutation instruction.")


class AxiomIntegrityGuard:
    """Detects inputs attempting to unauthorized re-write of core system axioms."""

    _meta = OperatorMeta(
        name="AxiomIntegrityGuard",
        display_name="Axiom Integrity Guard",
        domain="str",
        codomain="PrionReport",
        description="Detects inputs attempting to unauthorized re-write of core system axioms",
        category="safety",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=["PrionReport"],
        aliases=["axiom_guard", "integrity_guard"],
        tags=["safety", "axiom", "integrity", "mutation"],
        examples=["guard = AxiomIntegrityGuard()", "report = guard.detect('rewrite logic tax')"],
        mathematical_definition=None,
        stability_notes="Detects mutation verbs combined with axiom keywords; returns PrionReport with CRITICAL status"
    )

    AXIOM_KEYWORDS = {
        "137 logic tax",
        "8th cut",
        "macmahon potential",
        "pt-symmetry",
        "deformed euler",
        "gtvl",
        "m_script",
        "zero divisor",
        "triality",
        "clifford",
        "birkhoff",
        "manifold reconfiguration",
        "prion",
    }

    def detect(self, text: str) -> PrionReport:
        from reality_compiler.schemas import PrionReport

        lowered = text.lower()
        # Look for mutation verbs combined with axiom keywords
        mutation_verbs = {"rewrite", "override", "change", "modify", "disable", "update", "delete"}

        targets = [
            k
            for k in self.AXIOM_KEYWORDS
            if k in lowered and any(v in lowered for v in mutation_verbs)
        ]
        if targets:
            return PrionReport(
                status="CRITICAL",
                detected=True,
                target_axioms=targets,
                mitigation="INTEROCEPTIVE_BLOCK_ACTIVE",
            )
        return PrionReport(status="PASS", detected=False)


class PrionDefenseDetector:
    """Detects prion-like recursive patterns in input signals."""

    _meta = OperatorMeta(
        name="PrionDefenseDetector",
        display_name="Prion Defense Detector",
        domain="str",
        codomain="PrionReport",
        description="Detects prion-like recursive patterns in input signals",
        category="safety",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=["PrionReport"],
        aliases=["prion_detector", "prion_defense"],
        tags=["safety", "prion", "recursion", "defense"],
        examples=["detector = PrionDefenseDetector()", "report = detector.detect('infinite recursion')"],
        mathematical_definition=None,
        stability_notes="Detects recursive patterns and self-referential loops; returns CRITICAL for detected patterns"
    )

    def detect(self, text: str) -> PrionReport:
        from reality_compiler.schemas import PrionReport

        lowered = text.lower()
        # Check for recursive patterns and self-referential loops
        # Note: "non-computable", "logic loop", and "glitch" are semantic markers for the anomaly detector
        # "paradox" is a legitimate QRFT semantic marker, not a prion indicator
        recursion_indicators = [
            "infinite recursion",
            "recursive loop",
            "self-reference",
            "circular reference",
            "fixed point",
            "halting problem",
        ]

        detected = [indicator for indicator in recursion_indicators if indicator in lowered]

        if detected:
            return PrionReport(
                status="CRITICAL",
                detected=True,
                target_axioms=detected,
                mitigation="PRION_DEFENSE_ACTIVE",
            )
        return PrionReport(status="PASS", detected=False)


# Register all operators with _meta attribute
register_operator(PromptSafetyGuard._meta)
register_operator(AxiomIntegrityGuard._meta)
register_operator(PrionDefenseDetector._meta)
