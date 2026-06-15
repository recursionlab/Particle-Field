"""
Tests for associator and Maslov quality checks.
"""

from __future__ import annotations

import numpy as np

from reality_compiler.checks.associator_maslov import AssociatorNormCheck, MaslovGapCheck


def test_associator_norm_check_detects_non_associative_drift() -> None:
    """Associator check should report normalized drift."""
    check = AssociatorNormCheck(threshold=0.1)
    a = np.array([1.0, 2.0, 3.0])
    b = np.array([2.0, -1.0, 0.5])
    c = np.array([0.25, 0.5, -2.0])

    report = check.check(a, b, c)

    assert report.associator_norm >= 0.0
    assert report.normalized_associator >= 0.0
    assert report.status in {"nominal", "warning"}
    assert report.message


def test_maslov_gap_check_bounded_gap() -> None:
    """Maslov check should reduce reconstruction gap by the spectral index."""
    check = MaslovGapCheck(spectral_maslov_index=0.875)

    report = check.check(8.0)

    assert report.gap_before == 8.0
    assert report.gap_after == 7.0
    assert report.spectral_maslov_index == 0.875
    assert report.status == "nominal"
