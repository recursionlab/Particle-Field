"""
Tests for Bianchi defect monitoring.
"""

from __future__ import annotations

import numpy as np

from reality_compiler.checks.bianchi import BianchiDefectMonitor


def test_bianchi_defect_monitor_accepts_symmetric_torsion() -> None:
    """Symmetric torsion should produce nominal Bianchi defect."""
    monitor = BianchiDefectMonitor(threshold=1e-6)

    report = monitor.check(np.array([[1.0, 0.2], [0.2, 3.0]], dtype=np.float64))

    assert report.defect_norm == 0.0
    assert report.normalized_defect == 0.0
    assert report.status == "nominal"
    assert report.message


def test_bianchi_defect_monitor_detects_asymmetric_torsion() -> None:
    """Asymmetric torsion should produce a warning Bianchi defect."""
    monitor = BianchiDefectMonitor(threshold=0.1)

    report = monitor.check(np.array([[1.0, 0.8], [0.1, 3.0]], dtype=np.float64))

    assert report.defect_norm > 0.0
    assert report.normalized_defect > 0.0
    assert report.status == "warning"
    assert report.message
