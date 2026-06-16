"""
Phase Profile Definitions - Pipeline stage configurations for different compilation modes.
Based on Apex-Omega 7-phase architecture (Foundation → Stabilize → Test → Implement → Verify).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

from reality_compiler.pipeline import PipelineContext, PipelineStage


class PipelinePhase(StrEnum):
    """Standard pipeline phases from Apex-Omega architecture."""

    FOUNDATION = "foundation"  # Phase 0: Stabilize foundation
    IDENTITY = "identity"  # Phase 1: Identity element fixes
    TRAJECTORY = "trajectory"  # Phase 2: Trajectory start fix
    ATTRACTOR = "attractor"  # Phase 3: Attractor detection rewrite
    TORSION = "torsion"  # Phase 4: Operator torsion
    NAMING = "naming"  # Phase 5: Naming precision
    EPIPLEXITY = "epiplexity"  # Phase 7: Epiplexity estimator
    STEERING = "steering"  # Phase 8: Steering loop
    CROSS_SESSION = "cross_session"  # Phase 9: Cross-session convergence (future)


@dataclass
class PhaseProfile:
    """Configuration profile for a compilation phase."""

    name: str
    phase: PipelinePhase
    description: str
    stages: list[type[PipelineStage] | Callable[[PipelineContext], Any]] = field(
        default_factory=list
    )
    dependencies: list[PipelinePhase] = field(default_factory=list)
    config_overrides: dict[str, Any] = field(default_factory=dict)
    risk_level: str = "low"  # low, medium, high
    estimated_duration_minutes: int = 30


PHASE_REGISTRY: dict[str, PhaseProfile] = {}


def register_phase_profile(profile: PhaseProfile) -> None:
    """Register a phase profile."""
    PHASE_REGISTRY[profile.name] = profile


def get_phase_profile(name: str) -> PhaseProfile:
    """Get a registered phase profile by name."""
    if name not in PHASE_REGISTRY:
        available = ", ".join(sorted(PHASE_REGISTRY.keys()))
        raise ValueError(f"Unknown phase profile '{name}'. Available: {available}")
    return PHASE_REGISTRY[name]


def list_phase_profiles() -> dict[str, dict[str, Any]]:
    """List all registered phase profiles with metadata."""
    return {
        name: {
            "phase": profile.phase.value,
            "description": profile.description,
            "stages": len(profile.stages),
            "dependencies": [d.value for d in profile.dependencies],
            "risk_level": profile.risk_level,
            "estimated_duration_minutes": profile.estimated_duration_minutes,
        }
        for name, profile in PHASE_REGISTRY.items()
    }


# ============================================================
# BUILT-IN PHASE PROFILES (Apex-Omega Architecture)
# ============================================================

# Phase 0: Foundation Stabilization
register_phase_profile(
    PhaseProfile(
        name="foundation_stabilization",
        phase=PipelinePhase.FOUNDATION,
        description="Clean corrupted files, install test framework, create smoke tests, verify spectral metrics",
        stages=[],  # Populated by orchestrator with phase-specific stages
        dependencies=[],
        config_overrides={"recursion_limit": 5},
        risk_level="low",
        estimated_duration_minutes=240,
    )
)

# Phase 1: Identity Element Fixes
register_phase_profile(
    PhaseProfile(
        name="identity_element_fixes",
        phase=PipelinePhase.IDENTITY,
        description="Fix createEmptySemanticState() omega=1/lambda=0, computeLambda empty=0, export identitySemanticState()",
        stages=[],
        dependencies=[PipelinePhase.FOUNDATION],
        config_overrides={},
        risk_level="low",
        estimated_duration_minutes=60,
    )
)

# Phase 2: Trajectory Start Fix
register_phase_profile(
    PhaseProfile(
        name="trajectory_start_fix",
        phase=PipelinePhase.TRAJECTORY,
        description="Modify FieldEngine.process() to push e-state as step 0 in trajectory",
        stages=[],
        dependencies=[PipelinePhase.IDENTITY],
        config_overrides={},
        risk_level="low",
        estimated_duration_minutes=90,
    )
)

# Phase 3: Attractor Detection Rewrite
register_phase_profile(
    PhaseProfile(
        name="attractor_detection_rewrite",
        phase=PipelinePhase.ATTRACTOR,
        description="Replace detectAttractor() with structural test using computeConvergence + particle classification",
        stages=[],
        dependencies=[PipelinePhase.TRAJECTORY],
        config_overrides={},
        risk_level="medium",
        estimated_duration_minutes=150,
    )
)

# Phase 4: Operator Torsion
register_phase_profile(
    PhaseProfile(
        name="operator_torsion",
        phase=PipelinePhase.TORSION,
        description="Implement computeOperatorTorsion() measuring ordering sensitivity (fold 3+ non-associativity)",
        stages=[],
        dependencies=[PipelinePhase.ATTRACTOR],
        config_overrides={},
        risk_level="medium",
        estimated_duration_minutes=240,
    )
)

# Phase 5: Naming Precision
register_phase_profile(
    PhaseProfile(
        name="naming_precision",
        phase=PipelinePhase.NAMING,
        description="Rename initialState -> groundedState, document identitySemanticState as 'e'",
        stages=[],
        dependencies=[PipelinePhase.TORSION],
        config_overrides={},
        risk_level="low",
        estimated_duration_minutes=30,
    )
)

# Phase 7: Epiplexity Estimator
register_phase_profile(
    PhaseProfile(
        name="epiplexity_estimator",
        phase=PipelinePhase.EPIPLEXITY,
        description="Add computeEpiplexityEstimate() from Q3 trajectory, epiplexitySchema to DTO, wire into orchestrator",
        stages=[],
        dependencies=[PipelinePhase.NAMING],
        config_overrides={},
        risk_level="low",
        estimated_duration_minutes=90,
    )
)

# Phase 8: Steering Loop
register_phase_profile(
    PhaseProfile(
        name="steering_loop",
        phase=PipelinePhase.STEERING,
        description="Create steeringService.ts, generate directives from Q3 state, wire second-pass extraction loop",
        stages=[],
        dependencies=[PipelinePhase.EPIPLEXITY],
        config_overrides={},
        risk_level="medium",
        estimated_duration_minutes=240,
    )
)

# Phase 9: Cross-Session Convergence (Future)
register_phase_profile(
    PhaseProfile(
        name="cross_session_convergence",
        phase=PipelinePhase.CROSS_SESSION,
        description="Session domain tagging, cross-session trajectory aggregation, CKA similarity computation",
        stages=[],
        dependencies=[PipelinePhase.STEERING],
        config_overrides={},
        risk_level="high",
        estimated_duration_minutes=480,
    )
)


# ============================================================
# PRESET PIPELINE PROFILES
# ============================================================

PRESET_PIPELINES: dict[str, list[str]] = {
    "minimal": ["foundation_stabilization", "identity_element_fixes"],
    "standard": [
        "foundation_stabilization",
        "identity_element_fixes",
        "trajectory_start_fix",
        "attractor_detection_rewrite",
    ],
    "full": [
        "foundation_stabilization",
        "identity_element_fixes",
        "trajectory_start_fix",
        "attractor_detection_rewrite",
        "operator_torsion",
        "naming_precision",
        "epiplexity_estimator",
        "steering_loop",
    ],
    "research": [
        "foundation_stabilization",
        "identity_element_fixes",
        "trajectory_start_fix",
        "attractor_detection_rewrite",
        "operator_torsion",
        "naming_precision",
        "epiplexity_estimator",
        "steering_loop",
        "cross_session_convergence",
    ],
}


def get_preset_pipeline(preset: str) -> list[PhaseProfile]:
    """Get a preset pipeline as list of PhaseProfiles."""
    if preset not in PRESET_PIPELINES:
        raise ValueError(f"Unknown preset '{preset}'. Available: {list(PRESET_PIPELINES.keys())}")
    return [get_phase_profile(name) for name in PRESET_PIPELINES[preset]]
