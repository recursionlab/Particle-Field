"""
Tests for external ARC validation.
"""

from __future__ import annotations

from reality_compiler import RealityCompiler, RealityCompilerConfig
from reality_compiler.metrics.arc import ARCExternalFeedback, ARCMetric


def test_arc_external_feedback_reduces_score_when_negative() -> None:
    """External feedback should be able to falsify ARC."""
    compiler = RealityCompiler(RealityCompilerConfig(coherence_proxy=10.0))
    result = compiler.compile_reality("stable contract")

    metric = ARCMetric()
    negative = metric.compute_from_result(
        result,
        ARCExternalFeedback(
            user_found_output_useful=False,
            user_followed_recommendation=False,
            contradiction_resolved=False,
            trace_reviewed=False,
            session_completed=False,
        ),
    )
    positive = metric.compute_from_result(
        result,
        ARCExternalFeedback(
            user_found_output_useful=True,
            user_followed_recommendation=True,
            contradiction_resolved=True,
            trace_reviewed=True,
            session_completed=True,
        ),
    )

    assert negative.overall < positive.overall
    assert negative.components["external_validation"].score == 0.0
    assert positive.components["external_validation"].score == 1.0
