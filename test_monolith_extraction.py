"""Regression tests for behavior extracted from the retired monolith."""

from __future__ import annotations

import numpy as np
import pytest

from reality_compiler import CompileResult, RealityCompiler
from reality_compiler.field.lagrangian import compute_lagrangian
from reality_compiler.field.projector import project_to_bulk
from reality_compiler.pipeline import PipelineContext, stage_reconfigure_meta_priors
from reality_compiler.types import TorsionTensor


def test_project_to_bulk_uses_vectorized_monolith_mapping() -> None:
    """Vectorized bulk projection should match the retired monolith coordinate mapping."""
    bulk = project_to_bulk(np.array([10.0, 10.0, 20.0], dtype=np.float64), bulk_size=4)

    assert bulk.shape == (4, 4, 4)
    assert bulk[2, 2, 0] == 2.0
    assert bulk[0, 1, 1] == 1.0


def test_compute_lagrangian_includes_sedenion_annihilation_energy() -> None:
    """Lagrangian should include the monolith's sedenion zero-divisor annihilation energy."""
    boundary = np.array([1.0, -1.0, 1.0, -1.0], dtype=np.float64)
    missing = np.zeros_like(boundary)
    torsion = TorsionTensor(np.array([[0.0]], dtype=np.float64))

    base = compute_lagrangian(
        boundary,
        missing,
        torsion,
        alpha=0.1,
        beta=0.5,
        gamma=0.8,
        theta=1.0,
        eta=0.3,
        annihilation_energy=0.0,
    )
    with_annihilation = compute_lagrangian(
        boundary,
        missing,
        torsion,
        alpha=0.1,
        beta=0.5,
        gamma=0.8,
        theta=1.0,
        eta=0.3,
        annihilation_energy=5.0,
    )

    assert with_annihilation == pytest.approx(base + 5.0)


def test_reconfigure_meta_priors_stage_extracts_monolith_auto_tuning() -> None:
    """Semantic marker auto-tuning should be available as a modular pipeline stage."""
    ctx = PipelineContext(
        input_signal="chaos entropy paradox loop unity stable missing gap",
        config=None,  # type: ignore[arg-type]
        rng=np.random.default_rng(0),
        alpha=0.1,
        beta=0.5,
        gamma=0.8,
        theta=1.0,
        eta=0.3,
        coherence_proxy=100.0,
        lacunon_charges=[],
        memory_lattice=None,  # type: ignore[arg-type]
        ghost_trace_manager=None,  # type: ignore[arg-type]
        glitchon_detector=None,  # type: ignore[arg-type]
        fold_transition=None,  # type: ignore[arg-type]
    )

    stage_reconfigure_meta_priors(ctx)

    assert ctx.alpha == pytest.approx(0.1 * 1.2 * 1.1)
    assert ctx.eta == pytest.approx(0.3 * 1.5 * 1.3)
    assert ctx.beta > 0.5
    assert ctx.gamma == pytest.approx(0.8 * 1.2)
    assert ctx.theta == pytest.approx(1.0 * 1.5 * 1.2)


def test_compile_result_preserves_retired_monolith_legacy_aliases() -> None:
    """Legacy aliases from the retired monolith should round-trip through CompileResult."""
    raw = {
        "Reality_Axes": {"obj_subj": 0.2, "priv_pub": -0.1, "var_inv": 0.4, "pres_ext": 0.6},
        "Adjoint_Convergence_Gap": 0.125,
        "Semantic_Shear": 0.0,
        "Recursive_Depth_Index": 2,
        "Topological_Audit": {"status": "PASS", "corrections": []},
        "Anchor_ID": "anchor-1",
        "System_Signature": "Ψ-CIME-UOTS-HFKP-MA",
        "Lagrangian_L_D": 1.0,
        "Reconstruction_Gap": 0.0,
        "Semantic_Curvature_κ": 0.0,
        "Birkhoff_Convergence_Ratio": 1.0,
        "Field_Emergence": "Stabilon (Recursive Fixpoint)",
        "Glitchon_Report": {},
        "Current_Eta_Parameter": 0.3,
        "Semantic_Photons": [],
        "Routing_Alignment_Scores": {},
        "Aeonic_Refraction": None,
        "Still_Whirl_AIRSS": 1.0,
        "Still_Whirl_AIRSS_Report": {"score": 1.0},
        "Memory_State": {},
        "Status": "Reality Compiled from Structural Fractures",
        "Is_Rerun_After_Glitchon": False,
    }

    contract = CompileResult.from_legacy_result(raw)
    legacy = contract.to_legacy_dict()

    assert legacy["Reality_Axes"] == raw["Reality_Axes"]
    assert legacy["Adjoint_Convergence_Gap"] == raw["Adjoint_Convergence_Gap"]
    assert legacy["Semantic_Shear"] == raw["Semantic_Shear"]
    assert legacy["Recursive_Depth_Index"] == raw["Recursive_Depth_Index"]
    assert legacy["Topological_Audit"] == raw["Topological_Audit"]


def test_compiler_meta_mutate_operators_extracts_monolith_behavior() -> None:
    """Explicit compiler method should preserve retired monolith operator mutation."""
    compiler = RealityCompiler()
    original_eta = compiler.eta

    compiler.meta_mutate_operators()

    assert compiler.eta_op.name == "Eta_asymmetric"
    assert compiler.eta == pytest.approx(original_eta * 1.01)
