"""
Phase Architecture for RealityCompiler - 7-Phase Pipeline Profiles.
Based on Apex-Omega phase architecture for recursive semantic compilation.
"""

from __future__ import annotations

from .orchestrator import PhaseOrchestrator, run_phase_pipeline
from .profiles import (
    PHASE_REGISTRY,
    PhaseProfile,
    PipelinePhase,
    get_phase_profile,
    list_phase_profiles,
    register_phase_profile,
)

__all__ = [
    "PhaseProfile",
    "PipelinePhase",
    "get_phase_profile",
    "list_phase_profiles",
    "register_phase_profile",
    "PHASE_REGISTRY",
    "PhaseOrchestrator",
    "run_phase_pipeline",
]
