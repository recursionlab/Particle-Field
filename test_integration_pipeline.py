from unittest.mock import patch

import pytest

from reality_compiler.compiler import RealityCompiler
from reality_compiler.config import GlitchonConfig, RealityCompilerConfig


@pytest.mark.asyncio
async def test_full_compilation_cycle():
    """Verify that RealityCompiler can process a complex signal through the entire pipeline."""
    config = RealityCompilerConfig(
        coherence_proxy=10.0, glitchon_config=GlitchonConfig(max_recursion_depth=5)
    )
    compiler = RealityCompiler(config)
    await compiler.initialize()

    # Input designed to trigger several stages:
    # 'fold', 'paradox', 'unity' -> LexicalUnificationStage axis charges
    # '<html>' -> UnstructuredPreProcessorStage cleanup
    input_signal = (
        "<html><body>We must find the unity within the fold of the paradox loop.</body></html>"
    )

    result = await compiler.compile_reality(input_signal)

    # Verify result structure and core metrics
    assert result.trace_id.startswith("trc-")
    assert result.lagrangian_l_d != 0.0
    assert result.confidence_score > 0
    assert result.status == "Reality Compiled from Structural Fractures"

    # Verify memory state persistence truncated tag
    assert result.anchor_id is not None
    anchors = await compiler.store.list_anchors(limit=1)
    assert len(anchors) == 1
    # Check if the title was extracted correctly and truncated for the memory tag
    assert "unity" in anchors[0]["1_Tag"].lower()


@pytest.mark.asyncio
async def test_compilation_with_ghost_reseed():
    """Verify that a compilation can be re-seeded from a previous failure's GhostTrace."""
    compiler = RealityCompiler(RealityCompilerConfig(coherence_proxy=1.0))
    await compiler.initialize()

    # 1. Trigger a failure to generate a ghost trace via patching
    with patch(
        "reality_compiler.pipeline.run_pipeline", side_effect=RuntimeError("Topological Tearing")
    ):
        with pytest.raises(Exception):
            await compiler.compile_reality("Problematic input")

    assert len(compiler.ghost_traces) >= 1
    ghost_id = compiler.ghost_traces[-1]["trace_id"]

    # 2. Get reseed payload
    payload = compiler.ghost_residue_reinjector(ghost_id)
    assert payload is not None

    # 3. Compile with reseed - should succeed as the patch is gone
    result = await compiler.compile_reality("Recovered input", reseed_payload=payload)
    assert result.lagrangian_l_d is not None
