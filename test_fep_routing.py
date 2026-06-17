"""
Tests for FEP+ axis routing behavior.
"""

from __future__ import annotations

import numpy as np

from reality_compiler.routing.intent import IntentRouter, RealityAxis, WassersteinMetric


def test_wasserstein_metric_returns_finite_distance() -> None:
    """Routing metric should return a finite distance for a simple partition."""
    metric = WassersteinMetric()
    distance = metric.distance(
        np.array([1.0, 0.0, 0.0, 0.0]), IntentRouter.from_axes().partitions["epistemic"]
    )

    assert distance >= 0.0
    assert np.isfinite(distance)


def test_intent_router_prefers_epistemic_axis_for_objective_subjective_signal() -> None:
    """FEP+ routing should select epistemic for high objective-subjective signal."""
    router = IntentRouter.from_axes(
        RealityAxis(obj_subj=4.0, priv_pub=0.0, var_inv=0.0, pres_ext=0.0)
    )

    decision = router.route(RealityAxis(obj_subj=4.0, priv_pub=0.0, var_inv=0.0, pres_ext=0.0))

    assert decision.target == "epistemic"
    assert decision.distance >= 0.0
    assert set(decision.alignment_scores) == {"epistemic", "ontic", "morphic"}
    assert all(np.isfinite(value) for value in decision.alignment_scores.values())


def test_intent_router_prefers_ontic_axis_for_private_public_signal() -> None:
    """FEP+ routing should select ontic for high private-public signal."""
    router = IntentRouter.from_axes(
        RealityAxis(obj_subj=0.0, priv_pub=4.0, var_inv=0.0, pres_ext=0.0)
    )

    decision = router.route(RealityAxis(obj_subj=0.0, priv_pub=4.0, var_inv=0.0, pres_ext=0.0))

    assert decision.target == "ontic"
    assert decision.distance >= 0.0


def test_intent_router_prefers_morphic_axis_for_variational_signal() -> None:
    """FEP+ routing should select morphic for high variational-invariant signal."""
    router = IntentRouter.from_axes(
        RealityAxis(obj_subj=0.0, priv_pub=0.0, var_inv=4.0, pres_ext=0.0)
    )

    decision = router.route(RealityAxis(obj_subj=0.0, priv_pub=0.0, var_inv=4.0, pres_ext=0.0))

    assert decision.target == "morphic"
    assert decision.distance >= 0.0
