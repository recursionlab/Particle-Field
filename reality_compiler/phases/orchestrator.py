"""
Phase Orchestrator - Executes phase pipelines with dependency resolution and verification.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any, cast

from reality_compiler.pipeline import PipelineContext, PipelineStage

from .profiles import (
    PhaseProfile,
    PipelinePhase,
    get_preset_pipeline,
)

logger = logging.getLogger("reality_compiler.phases.orchestrator")

# Type for stage: either a PipelineStage subclass or a callable
StageType = type[PipelineStage] | Callable[[PipelineContext], Any] | PipelineStage


class PhaseOrchestrator:
    """Orchestrates execution of phase pipelines with dependency resolution."""

    def __init__(self, config: Any = None):
        self.config = config
        self.execution_log: list[dict[str, Any]] = []

    def resolve_dependencies(self, profiles: list[PhaseProfile]) -> list[PhaseProfile]:
        """Topologically sort profiles by dependencies."""
        # Build dependency graph
        name_to_profile = {p.name: p for p in profiles}
        visited = set()
        temp = set()
        result = []

        def visit(profile: PhaseProfile) -> None:
            if profile.name in visited:
                return
            if profile.name in temp:
                raise ValueError(f"Circular dependency detected involving {profile.name}")
            temp.add(profile.name)
            for dep in profile.dependencies:
                if dep.value in name_to_profile:
                    visit(name_to_profile[dep.value])
            temp.remove(profile.name)
            visited.add(profile.name)
            result.append(profile)

        for profile in profiles:
            visit(profile)

        return result

    async def run_phase(
        self,
        profile: PhaseProfile,
        ctx: PipelineContext,
        stage_factory: Any = None,
    ) -> PipelineContext:
        """Execute a single phase profile."""
        logger.info(f"Starting phase: {profile.name} ({profile.phase.value})")

        # Get stages for this phase (factory provides them based on phase)
        stages = profile.stages
        if stage_factory and not stages:
            stages = stage_factory.get_stages_for_phase(profile.phase)

        if not stages:
            logger.warning(f"No stages defined for phase {profile.name}, skipping")
            return ctx

        # Execute stages sequentially
        for stage in stages:
            stage_instance: PipelineStage | Callable[[PipelineContext], Any]
            if isinstance(stage, type) and issubclass(stage, PipelineStage):
                stage_instance = stage()
            else:
                stage_instance = stage

            try:
                if hasattr(stage_instance, "execute"):
                    ctx = await stage_instance.execute(ctx)
                else:
                    ctx = cast(Callable[[PipelineContext], Any], stage_instance)(ctx)
                logger.debug(f"Completed stage: {stage_instance.__class__.__name__}")
            except Exception as e:
                logger.error(f"Stage failed in phase {profile.name}: {e}")
                raise

        self.execution_log.append(
            {
                "phase": profile.name,
                "phase_type": profile.phase.value,
                "stages_executed": len(stages),
                "status": "completed",
            }
        )

        logger.info(f"Phase {profile.name} completed successfully")
        return ctx

    async def run_pipeline(
        self,
        preset_or_profiles: str | list[PhaseProfile],
        ctx: PipelineContext,
        stage_factory: Any = None,
    ) -> PipelineContext:
        """Execute a full pipeline (preset name or list of profiles)."""
        if isinstance(preset_or_profiles, str):
            profiles = get_preset_pipeline(preset_or_profiles)
        else:
            profiles = preset_or_profiles

        # Resolve dependencies
        sorted_profiles = self.resolve_dependencies(profiles)

        logger.info(f"Running pipeline with {len(sorted_profiles)} phases")

        for profile in sorted_profiles:
            ctx = await self.run_phase(profile, ctx, stage_factory)

            # Verify phase completion criteria
            if not self._verify_phase(profile, ctx):
                raise RuntimeError(f"Phase verification failed: {profile.name}")

        return ctx

    def _verify_phase(self, profile: PhaseProfile, ctx: PipelineContext) -> bool:
        """Verify phase completion criteria based on phase type."""
        # Phase-specific verification logic would go here
        # For now, basic checks
        if profile.phase == PipelinePhase.FOUNDATION:
            return True  # Foundation always passes if no exception
        if profile.phase == PipelinePhase.IDENTITY:
            return bool(ctx.result.get("identity_verified", True))
        if profile.phase == PipelinePhase.TRAJECTORY:
            return len(ctx.torsion_signature) > 0
        return True


async def run_phase_pipeline(
    preset: str,
    ctx: PipelineContext,
    stage_factory: Any = None,
    config: Any = None,
) -> PipelineContext:
    """Convenience function to run a phase pipeline."""
    orchestrator = PhaseOrchestrator(config)
    return await orchestrator.run_pipeline(preset, ctx, stage_factory)
