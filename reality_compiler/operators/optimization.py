"""
Pipeline Optimization Engine - Minimizes semantic shear in the compilation braid.
"""

import logging
from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    from reality_compiler.pipeline import PipelineContext, PipelineStage, PipelineStageType

logger = logging.getLogger("reality_compiler.operators.optimization")


class PipelineOptimizer:
    """
    Utility to minimize 'Semantic Shear' in the compilation braid.
    Uses commutator norms [A, B] to detect topological noise in stage ordering.
    """

    @staticmethod
    async def calculate_shear(
        stage_a: "PipelineStage", stage_b: "PipelineStage", ctx: "PipelineContext"
    ) -> float:
        """Measures non-commutativity between two stages relative to boundary field."""
        try:
            # Create independent clones to prevent context leakage during simulation
            ctx_ab = ctx.model_copy(deep=True)
            ctx_ba = ctx.model_copy(deep=True)

            # Simulated sequential application AB
            res_ab = await stage_b.execute(await stage_a.execute(ctx_ab))
            field_ab = res_ab.boundary_field

            # Simulated sequential application BA
            res_ba = await stage_a.execute(await stage_b.execute(ctx_ba))
            field_ba = res_ba.boundary_field

            if field_ab is None or field_ba is None or field_ab.size != field_ba.size:
                return 0.0

            return float(np.linalg.norm(field_ab - field_ba))
        except Exception as e:
            logger.debug(f"Shear calculation failed for {stage_a.name}/{stage_b.name}: {e}")
            return 0.0

    @classmethod
    async def optimize_sequence(
        cls, stages: list["PipelineStageType"], ctx: "PipelineContext"
    ) -> list["PipelineStageType"]:
        """
        Reorders stages to minimize total semantic shear.
        """
        from reality_compiler.pipeline import PipelineStage

        optimized = list(stages)
        n = len(optimized)

        for i in range(n - 1):
            s1, s2 = optimized[i], optimized[i + 1]
            if isinstance(s1, PipelineStage) and isinstance(s2, PipelineStage):
                shear_12 = await cls.calculate_shear(s1, s2, ctx)
                shear_21 = await cls.calculate_shear(s2, s1, ctx)

                if shear_21 < shear_12:
                    logger.info(
                        f"Optimizer: Swapping {s1.name}/{s2.name} (Shear: {shear_12:.4f} -> {shear_21:.4f})"
                    )
                    optimized[i], optimized[i + 1] = optimized[i + 1], optimized[i]

        return optimized
