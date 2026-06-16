"""
Prompt Validator Service - Syntax validation, structural analysis, and quality scoring.
Based on MetaStructural GTVL highlighter + prompt validator patterns.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from enum import StrEnum


class PromptCategory(StrEnum):
    """Prompt classification categories from MetaStructural GTVL validator."""

    STRUCTURAL = "structural"  # Contains GTVL/QRFT structural blocks
    INQUIRY = "inquiry"  # Question-form prompt
    INFORMATIONAL = "informational"  # Natural narrative seed
    COMMAND = "command"  # Direct command/imperative
    LACUNON = "lacunon"  # Empty/missing prompt


@dataclass
class ValidationResult:
    category: PromptCategory
    score: float
    has_structural_blocks: bool = False
    has_keywords: bool = False
    is_question: bool = False
    keyword_matches: list[str] = field(default_factory=list)
    structural_issues: list[str] = field(default_factory=list)
    suggestions: list[str] = field(default_factory=list)


# GTVL/QRFT keywords detected by MetaStructural highlighter
GTVL_KEYWORDS = [
    "ALIGN_MANIFOLD",
    "EVALUATE_LAGRANGIAN",
    "PERMUTATE_SINGULARITY",
    "CLIFFORD",
    "G2_BRAID",
    "EP_COHOMOLOGY",
    "d_s_rigid",
    "torsion",
    "lacunon",
    "glitchon",
    "fluxon",
    "lagrangian",
    "cohomology",
    "spectral",
]

STRUCTURAL_MARKERS = [
    "fold",
    "collapse",
    "loop",
    "paradox",
    "unity",
    "gap",
    "recursion",
    "manifold",
    "torsion",
    "lacunon",
    "glitchon",
    "compile",
    "anchor",
    "sheaf",
    "morphism",
]

QUESTION_PATTERNS = [
    r"^(explain|how|why|what|describe|tell|show|find|list|define)",
    r"\?$",
]


class PromptValidator:
    """
    Validates and classifies prompt input for the RealityCompiler.
    Mirrors MetaStructural's validatePromptGTVL() and highlightGTVL() functions.
    """

    def validate(self, text: str) -> ValidationResult:
        if not text or not text.strip():
            return ValidationResult(
                category=PromptCategory.LACUNON,
                score=0.0,
                suggestions=["Provide input text to compile"],
            )

        has_structural = "{" in text and "}" in text
        has_keywords = any(kw.lower() in text.lower() for kw in GTVL_KEYWORDS)
        is_question = any(re.search(p, text.strip().lower()) for p in QUESTION_PATTERNS)

        keyword_matches = [kw for kw in GTVL_KEYWORDS if kw.lower() in text.lower()]
        structural_markers = [m for m in STRUCTURAL_MARKERS if m in text.lower()]

        # Calculate score based on structure density
        structural_density = len(structural_markers) / max(len(text.split()), 1)
        keyword_density = len(keyword_matches) / max(len(text.split()), 1)
        score = min(structural_density * 5 + keyword_density * 3, 1.0)

        issues: list[str] = []
        suggestions: list[str] = []

        if not has_structural and not has_keywords and not is_question:
            category = PromptCategory.INFORMATIONAL
            suggestions.append("Consider adding GTVL structural blocks for deeper compilation")
            suggestions.append("Try ALIGN_MANIFOLD { ... } for geometric alignment")
        elif has_keywords and has_structural:
            category = PromptCategory.STRUCTURAL
            suggestions.append("Structural blocks detected — compiling in full manifold mode")
        elif is_question:
            category = PromptCategory.INQUIRY
            suggestions.append("Question-form detected — dual-pass verification enabled")
        else:
            category = PromptCategory.COMMAND
            suggestions.append("Directive detected — executing as procedural compilation")

        # Structural validation
        if has_structural:
            if text.count("{") != text.count("}"):
                issues.append("Mismatched structural braces")
            if len(text) > 5000 and structural_density < 0.01:
                issues.append("Low structural density for long input")

        return ValidationResult(
            category=category,
            score=round(score, 4),
            has_structural_blocks=has_structural,
            has_keywords=has_keywords,
            is_question=is_question,
            keyword_matches=keyword_matches,
            structural_issues=issues,
            suggestions=suggestions,
        )

    def highlight(self, text: str) -> str:
        """Apply GTVL syntax highlighting (produces ANSI-colored text)."""
        if not text:
            return ""

        result = text

        # Highlight keywords with bold markers
        for kw in GTVL_KEYWORDS:
            result = re.sub(
                rf"\b{kw}\b",
                lambda m: f"**{m.group(0)}**",
                result,
                flags=re.IGNORECASE,
            )

        # Highlight structural markers
        for marker in STRUCTURAL_MARKERS:
            result = re.sub(
                rf"\b{marker}\b",
                lambda m: f"*{m.group(0)}*",
                result,
                flags=re.IGNORECASE,
            )

        return result

    def get_decoration(self, text: str) -> str:
        """Get ANSI color class/style for prompt type."""
        result = self.validate(text)
        if result.category == PromptCategory.STRUCTURAL:
            return "VALID: Contains structural procedural blocks"
        if result.category == PromptCategory.INQUIRY:
            return "INQUIRY: Multimodal inquiry form detected"
        if result.category == PromptCategory.LACUNON:
            return "EMPTY: No input provided"
        if result.category == PromptCategory.COMMAND:
            return "COMMAND: Direct compilation directive"
        return "INFORMATIONAL: Natural narrative seed"


# Singleton instance
_validator: PromptValidator | None = None


def get_validator() -> PromptValidator:
    global _validator
    if _validator is None:
        _validator = PromptValidator()
    return _validator
