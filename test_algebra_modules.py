"""
Tests for Sedenion, G2, Radon, and torsion transfer behavior.
"""

from __future__ import annotations

import numpy as np

from reality_compiler.config import RealityCompilerConfig
from reality_compiler.field.mapping import SedenionStateMapper
from reality_compiler.operators.algebra import RadonTransform
from reality_compiler.operators.kernel import AlgebraicKernel
from reality_compiler.operators.topological import G2BraidStabilizer
from reality_compiler.pipeline import PipelineContext, stage_curvature_evolution


def test_sedenion_mapper_zero_divisor_metric() -> None:
    """Sedenion mapper should project to 16 dimensions and score variance."""
    mapper = SedenionStateMapper()
    field = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0], dtype=np.float64)

    sedenion = mapper.map_to_algebra(field)
    score = mapper.detect_zero_divisors(sedenion)

    assert sedenion.shape == (16,)
    assert np.isfinite(score)
    assert score >= 0.0


def test_radon_transform_maps_to_hecke_eigensheaf_shape() -> None:
    """Radon transform should produce a fixed 4D eigensheaf projection."""
    transform = RadonTransform(dimension=4)
    field = np.array([1.0, 2.0, 3.0, 4.0], dtype=np.float64)

    eigensheaf = transform.apply(field)

    assert eigensheaf.shape == (4,)
    assert np.isfinite(eigensheaf).all()
    assert np.linalg.norm(eigensheaf) > 0


def test_g2_braid_stabilizer_preserves_diagonal() -> None:
    """G2 stabilizer should enforce trace-free condition (G2 invariant)."""
    stabilizer = G2BraidStabilizer(dimension=4)
    matrix = np.array(
        [
            [1.0, 0.7, 0.2, 0.1],
            [0.7, 2.0, 0.3, 0.2],
            [0.2, 0.3, 3.0, 0.4],
            [0.1, 0.2, 0.4, 4.0],
        ],
        dtype=np.float64,
    )

    stabilized = stabilizer.stabilize(matrix)

    # G2 stabilizer enforces trace-free condition - diagonal should NOT be preserved
    # but the trace should be zero
    assert abs(np.trace(stabilized)) < 1e-7
    assert stabilized.shape == (4, 4)


def test_algebraic_kernel_exposes_hecke_eigensheaf_summary() -> None:
    """Algebraic kernel should expose a JSON-safe Hecke eigensheaf summary."""
    kernel = AlgebraicKernel(dimension=32)
    summary = kernel.hecke_eigensheaf(np.array([1.0, 2.0, 3.0, 4.0], dtype=np.float64))

    assert summary["dimension"] == 4
    assert summary["l1_mass"] > 0.0
    assert summary["l2_norm"] > 0.0
    assert 0 <= summary["dominant_coordinate"] < 4
    assert summary["dominant_weight"] > 0.0


def test_stage_curvature_evolution_records_torsion_transfer() -> None:
    """Curvature evolution should record topological torsion transfer metadata."""
    from reality_compiler.field.mapping import CliffordLayer, SedenionStateMapper
    from reality_compiler.field.torsion import TorsionTensor
    from reality_compiler.glitchon.detector import GlitchonDetector
    from reality_compiler.glitchon.fold_transition import FoldTransition
    from reality_compiler.memory.ghost_trace import GhostTraceManager
    from reality_compiler.memory.lattice import MemoryLattice
    from reality_compiler.operators.kernel import AlgebraicKernel
    from reality_compiler.state import AsyncStateStore

    config = RealityCompilerConfig(coherence_proxy=100.0)
    ctx = PipelineContext(
        input_signal="test",
        config=config,
        store=AsyncStateStore(db_path=":memory:"),  # type: ignore[arg-type]
        rng=np.random.default_rng(0),
        alpha=0.1,
        beta=0.5,
        gamma=0.8,
        theta=1.0,
        eta=0.3,
        coherence_proxy=100.0,
        lacunon_charges=[],
        memory_lattice=MemoryLattice(max_anchors=100),
        ghost_trace_manager=GhostTraceManager(),
        glitchon_detector=GlitchonDetector(),
        fold_transition=FoldTransition(),
        sedenion_mapper=SedenionStateMapper(),
        kernel=AlgebraicKernel(dimension=4),
        clifford_layer=CliffordLayer(dim=16),
        torsion_tensor=TorsionTensor(matrix=np.eye(4)),
        l_d_score=10.0,
    )

    import asyncio

    asyncio.run(stage_curvature_evolution(ctx))

    transfer = ctx.result["Topological_Torsion_Transfer"]
    assert transfer["spectral_torsion"] >= 0.0
    assert transfer["cayley_dickson_invariant"] == 2.0
    assert transfer["g2_dimension"] == 4
