"""
Capability Gap Registry - Tracks unimplemented or aspirational features.
Based on ROADMAP/TODO patterns and Meta-Structural self-identified gaps.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any


class GapSeverity(StrEnum):
    BLOCKING = "blocking"  # Prevents core functionality
    CRITICAL = "critical"  # Severely limits capability
    IMPORTANT = "important"  # Notable missing feature
    NICE_TO_HAVE = "nice_to_have"  # Enhancement


class GapStatus(StrEnum):
    IDENTIFIED = "identified"  # Known but unassigned
    INVESTIGATING = "investigating"  # Researching solution
    IN_PROGRESS = "in_progress"  # Being implemented
    BLOCKED = "blocked"  # Blocked by another gap or external dependency
    RESOLVED = "resolved"  # No longer a gap


@dataclass
class GapRecord:
    gap_id: str
    title: str
    description: str
    severity: GapSeverity
    status: GapStatus
    category: str  # e.g., "memory", "graph", "mcp", "compilation", "persistence", "routing"
    created: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    updated: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    resolve_prerequisite: str | None = None  # gap_id that must be resolved first
    depends_on: list[str] = field(default_factory=list)  # gap_ids this depends on
    notes: str = ""
    resolve_strategy: str | None = None
    estimated_effort: str = "unknown"  # "small", "medium", "large", "unknown"


# Current capability gaps extracted from project conventions, tests, and architecture
DEFAULT_GAPS: list[GapRecord] = [
    GapRecord(
        gap_id="GAP-001",
        title="sqlite-vec vector search",
        description="GraphStore lacks vector similarity search. sqlite-vec extension would enable semantic graph queries.",
        severity=GapSeverity.IMPORTANT,
        status=GapStatus.IDENTIFIED,
        category="graph",
        notes="Documented as future migration in graph/schema.py",
        resolve_strategy="Add sqlite-vec extension to SQLiteStateStore",
        estimated_effort="medium",
    ),
    GapRecord(
        gap_id="GAP-002",
        title="ChromaDB/Supermemory integration",
        description="GhostPersistenceStore uses filesystem JSON only. ChromaDB vector store would enable semantic trace retrieval.",
        severity=GapSeverity.NICE_TO_HAVE,
        status=GapStatus.IDENTIFIED,
        category="memory",
        notes="Hyperagent memory_engine.py uses ChromaDB + Supermemory Cloud",
        resolve_strategy="Add ChromaDB as optional backend with filesystem fallback",
        estimated_effort="medium",
    ),
    GapRecord(
        gap_id="GAP-003",
        title="Full FastAPI server scaffolding",
        description="server/ package has tools and validator modules but no FastAPI app or MCP server runner.",
        severity=GapSeverity.IMPORTANT,
        status=GapStatus.IDENTIFIED,
        category="mcp",
        notes="From TESTLAB patterns: need app.py, router, startup hooks",
        resolve_strategy="Create server/app.py with FastAPI app, MCP integration routes",
        estimated_effort="medium",
    ),
    GapRecord(
        gap_id="GAP-004",
        title="Reactive state bridge",
        description="No reactive state system for cross-module reactivity. From kanri Pinia store patterns.",
        severity=GapSeverity.IMPORTANT,
        status=GapStatus.IDENTIFIED,
        category="compilation",
        resolve_strategy="Implement EventBus-based reactive state with computed properties",
        estimated_effort="medium",
    ),
    GapRecord(
        gap_id="GAP-005",
        title="Epiplexity estimator",
        description="Phase profiles reference epiplexity but no estimator is implemented. From Apex-Omega Phase 7/8 plan.",
        severity=GapSeverity.IMPORTANT,
        status=GapStatus.IDENTIFIED,
        category="compilation",
        notes="Referenced in phases/profiles.py as epiplexity_weight",
        resolve_strategy="Implement epiplexity estimation: dimensionality × torsion × information_gain",
        estimated_effort="small",
    ),
    GapRecord(
        gap_id="GAP-006",
        title="MCP server runner",
        description="qrft_mcp_server.py exists but uses stdio transport only. No SSE/HTTP transport or dynamic tool loading.",
        severity=GapSeverity.IMPORTANT,
        status=GapStatus.IDENTIFIED,
        category="mcp",
        resolve_strategy="Extend MCP server with FastMCP/SSE transport and tool registry integration",
        estimated_effort="small",
    ),
    GapRecord(
        gap_id="GAP-007",
        title="Constitutional rule enforcement",
        description="GovernanceFramework rules lack automated enforcement. Rules are declarative only.",
        severity=GapSeverity.NICE_TO_HAVE,
        status=GapStatus.IDENTIFIED,
        category="governance",
        resolve_strategy="Wire check_fn callbacks into pipeline phases and compilation hooks",
        estimated_effort="medium",
    ),
    GapRecord(
        gap_id="GAP-008",
        title="No property-based tests",
        description="Hypothesis-based property tests are configured but not implemented for new modules.",
        severity=GapSeverity.IMPORTANT,
        status=GapStatus.IDENTIFIED,
        category="testing",
        resolve_strategy="Add @given tests for GraphStore, ConceptRegistry, GhostPersistenceStore",
        estimated_effort="medium",
    ),
    GapRecord(
        gap_id="GAP-009",
        title="Glitchon FoldTransition integration",
        description="GlitchonHuntOrchestrator is standalone. Not wired into GlitchonDetector or FoldTransition.",
        severity=GapSeverity.IMPORTANT,
        status=GapStatus.IDENTIFIED,
        category="compilation",
        resolve_strategy="HuntOrchestrator.execute_hunt() before FoldTransition.execute() in pipeline",
        estimated_effort="small",
    ),
    GapRecord(
        gap_id="GAP-010",
        title="No CLI entry point",
        description="No command-line interface for running RealityCompiler outside MCP server.",
        severity=GapSeverity.NICE_TO_HAVE,
        status=GapStatus.IDENTIFIED,
        category="compilation",
        resolve_strategy="Add console_scripts entry point in pyproject.toml with argparse",
        estimated_effort="small",
    ),
    GapRecord(
        gap_id="GAP-011",
        title="Governance rules provenance tracking",
        description="Each ConstitutionalRule has a provenance string, but no enforcement that provenance is accurate.",
        severity=GapSeverity.NICE_TO_HAVE,
        status=GapStatus.IDENTIFIED,
        category="governance",
        resolve_strategy="Add automated provenance audit against source files",
        estimated_effort="medium",
    ),
]


class CapabilityGapRegistry:
    """
    Registry for tracking known capability gaps in the RealityCompiler.
    Based on ROADMAP/TODO patterns from prototype repositories.
    """

    def __init__(self, gaps: list[GapRecord] | None = None):
        self._gaps: dict[str, GapRecord] = {}
        for gap in gaps or DEFAULT_GAPS:
            self._gaps[gap.gap_id] = gap

    def register(self, gap: GapRecord) -> None:
        if gap.gap_id in self._gaps:
            raise ValueError(f"Gap '{gap.gap_id}' already registered")
        self._gaps[gap.gap_id] = gap

    def get(self, gap_id: str) -> GapRecord | None:
        return self._gaps.get(gap_id)

    def list(
        self,
        status: GapStatus | None = None,
        severity: GapSeverity | None = None,
        category: str | None = None,
    ) -> list[GapRecord]:
        result = list(self._gaps.values())
        if status:
            result = [g for g in result if g.status == status]
        if severity:
            result = [g for g in result if g.severity == severity]
        if category:
            result = [g for g in result if g.category == category]
        return sorted(
            result, key=lambda g: (GapSeverity.__members__[g.severity.name].value, g.gap_id)
        )

    def update_status(
        self, gap_id: str, new_status: GapStatus, notes: str = ""
    ) -> GapRecord | None:
        gap = self._gaps.get(gap_id)
        if not gap:
            return None
        gap.status = new_status
        gap.updated = datetime.now(UTC).isoformat()
        if notes:
            gap.notes = notes
        return gap

    def close(self, gap_id: str, notes: str = "") -> GapRecord | None:
        return self.update_status(gap_id, GapStatus.RESOLVED, notes)

    def summary(self) -> dict[str, Any]:
        gaps = list(self._gaps.values())
        return {
            "total": len(gaps),
            "by_status": {
                status.value: len([g for g in gaps if g.status == status]) for status in GapStatus
            },
            "by_severity": {
                severity.value: len([g for g in gaps if g.severity == severity])
                for severity in GapSeverity
            },
            "by_category": {
                cat: len([g for g in gaps if g.category == cat])
                for cat in sorted({g.category for g in gaps})
            },
            "active_estimates": {
                g.gap_id: g.estimated_effort for g in gaps if g.status != GapStatus.RESOLVED
            },
        }


# Singleton access
_registry: CapabilityGapRegistry | None = None


def get_gap_registry() -> CapabilityGapRegistry:
    global _registry
    if _registry is None:
        _registry = CapabilityGapRegistry()
    return _registry
