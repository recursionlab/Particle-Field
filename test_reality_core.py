import hashlib
from unittest.mock import MagicMock

import pytest

from reality_compiler.pipeline import (
    ContentDeduplicationStage,
    UnstructuredPreProcessorStage,
    ValidateInputStage,
)
from reality_compiler.schemas import CompileRequest, CompileResult, RealityAxisSnapshot

# --- Schemas Tests ---


def test_compile_request_validation():
    """Verify input signal validation in CompileRequest."""
    # Valid inputs
    assert CompileRequest(input_signal="signal").input_signal == "signal"
    assert CompileRequest(input_signal="  with spaces  ").input_signal == "  with spaces  "

    # Invalid inputs (empty or whitespace only)
    with pytest.raises(ValueError, match="must contain at least one non-whitespace character"):
        CompileRequest(input_signal="")
    with pytest.raises(ValueError, match="must contain at least one non-whitespace character"):
        CompileRequest(input_signal="   \n\t  ")


def test_reality_axis_snapshot_initialization():
    """Verify RealityAxisSnapshot manual instantiation and field integrity."""
    snap = RealityAxisSnapshot(obj_subj=1.0, priv_pub=-1.0, var_inv=0.5, pres_ext=0.0)
    assert snap.obj_subj == 1.0
    assert snap.priv_pub == -1.0
    assert snap.var_inv == 0.5
    assert snap.pres_ext == 0.0


def test_compile_result_from_legacy_basic():
    """Verify transformation from legacy dictionary format to CompileResult."""
    legacy = {
        "Summary": "Unified Field Emergence",
        "Lagrangian_L_D": 42.0,
        "Reconstruction_Gap": 0.1,
        "Semantic_Curvature_κ": 0.5,
        "Field_Emergence": "Stabilon",
        "Confidence_Score": 0.95,
        "Status": "Success",
    }
    result = CompileResult.from_legacy_result(legacy)
    assert result.summary == legacy["Summary"]
    assert result.lagrangian_l_d == 42.0
    assert result.reconstruction_gap == 0.1
    assert result.semantic_curvature_kappa == 0.5
    assert result.confidence_score == 0.95
    assert result.status == legacy["Status"]


def test_compile_result_derived_fields():
    """Verify that uncertainty and dashboard status are derived correctly from gap/curvature."""
    # High gap scenario: results in 'inspect' status and custom uncertainty string
    legacy_high_gap = {
        "Summary": "Test",
        "Reconstruction_Gap": 5.0,
        "Semantic_Curvature_κ": 0.0,
        "Lagrangian_L_D": 0.0,
        "Confidence_Score": 0.0,  # Force derivation logic
    }
    res = CompileResult.from_legacy_result(legacy_high_gap)
    assert "reconstruction gap is elevated" in res.uncertainty.lower()
    assert res.dashboard_card["status"] == "inspect"
    # derived confidence = 1 / (1 + gap/10)
    assert res.confidence_score == pytest.approx(1.0 / (1.0 + 5.0 / 10.0))

    # High curvature scenario: results in 'inspect' status
    legacy_high_kappa = {
        "Summary": "Test",
        "Reconstruction_Gap": 0.0,
        "Semantic_Curvature_κ": 25.0,
        "Lagrangian_L_D": 0.0,
    }
    res = CompileResult.from_legacy_result(legacy_high_kappa)
    assert "curvature is high" in res.uncertainty.lower()
    assert res.dashboard_card["status"] == "inspect"


# --- Pipeline Stage Tests ---


@pytest.mark.asyncio
async def test_validate_input_stage_logic():
    """Ensure ValidateInputStage rejects bad signals in PipelineContext."""
    stage = ValidateInputStage()
    ctx = MagicMock()

    ctx.input_signal = "Valid signal content"
    assert await stage.execute(ctx) == ctx

    ctx.input_signal = "  "
    with pytest.raises(ValueError, match="input_signal must be a non-empty string"):
        await stage.execute(ctx)


@pytest.mark.asyncio
async def test_preprocessor_html_stripping():
    """Verify HTML tag removal in UnstructuredPreProcessorStage when HTML markers are present."""
    stage = UnstructuredPreProcessorStage()
    ctx = MagicMock()

    # Trigger stripping by including <html> or <body>
    ctx.input_signal = "<html><body>Check <a href='test'>this</a> out!</body></html>"
    await stage.execute(ctx)
    # Tags should be replaced by spaces and normalized
    assert ctx.input_signal == "Check this out!"


@pytest.mark.asyncio
async def test_content_deduplication_hashing():
    """Verify SHA256 hashing of the input signal for deduplication."""
    stage = ContentDeduplicationStage()
    ctx = MagicMock()

    signal = "The quick brown fox"
    ctx.input_signal = signal

    await stage.execute(ctx)
    expected_hash = hashlib.sha256(signal.encode()).hexdigest()
    assert ctx.content_hash == expected_hash
