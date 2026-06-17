"""
Tests for stable RealityCompiler product contracts.
"""

from __future__ import annotations

import pytest

from reality_compiler import CompileRequest, CompileResult, RealityCompiler, RealityCompilerConfig
from reality_compiler.serialization import dumps_json


def test_compile_request_rejects_empty_input() -> None:
    """Empty intent should be rejected at the schema boundary."""
    with pytest.raises(ValueError) as exc:
        CompileRequest(input_signal="")
    assert "input_signal" in str(exc.value)


@pytest.mark.asyncio
async def test_compile_result_contract_from_legacy_result() -> None:
    """Legacy symbolic output should convert into the stable product contract."""
    compiler = RealityCompiler(RealityCompilerConfig(coherence_proxy=10.0))
    raw = await compiler.compile_reality("fold paradox unity")
    legacy = raw.to_legacy_dict()
    contract = CompileResult.from_legacy_result(legacy)

    assert contract.run_id.startswith("run-")
    assert contract.trace_id.startswith("trc-")
    assert contract.summary
    assert contract.confidence_score >= 0.0
    assert contract.confidence_score <= 1.0
    assert contract.recommended_next_action
    assert contract.lagrangian_l_d == raw["Lagrangian_L_D"]
    assert contract.reality_axis.model_dump() == raw["Reality_Axis"]
    assert len(contract.semantic_photons) == len(raw["Semantic_Photons"])
    assert contract.aeonic_refraction is not None
    assert contract.aeonic_refraction.spectral_maslov_index == 0.875
    assert 0.0 <= contract.still_whirl_airss <= 1.0
    assert "score" in contract.still_whirl_airss_report
    assert contract.uncertainty
    assert contract.user_facing_explanation
    assert contract.dashboard_card["status"] in {"stable", "inspect", "low-confidence"}


@pytest.mark.asyncio
async def test_compile_result_round_trips_to_legacy_dict() -> None:
    """Stable contract should preserve compatibility with legacy dict consumers."""
    compiler = RealityCompiler(RealityCompilerConfig(coherence_proxy=10.0))
    raw = await compiler.compile_reality("stable contract")
    contract = CompileResult.from_legacy_result(raw)
    legacy = contract.to_legacy_dict()

    assert legacy["Summary"] == contract.summary
    assert legacy["Uncertainty"] == contract.uncertainty
    assert legacy["User_Facing_Explanation"] == contract.user_facing_explanation
    assert legacy["Dashboard_Card"] == contract.dashboard_card
    assert legacy["Confidence_Score"] == contract.confidence_score
    assert legacy["Reality_Axis"] == contract.reality_axis.model_dump()
    assert legacy["Still_Whirl_AIRSS"] == contract.still_whirl_airss
    assert legacy["Still_Whirl_AIRSS_Report"] == contract.still_whirl_airss_report
    assert dumps_json(legacy)
