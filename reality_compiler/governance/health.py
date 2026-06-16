"""
System Health Dashboard — Living System Brief, Tension Ledger, Promotion Pipeline.
Based on ULTRAPARA Living System Brief + sandbox workflow patterns:
  - spine/invariants/tensions framework
  - tension ledger (owner/status/next-action)
  - draft→canon promotion thresholds
  - system scan prompt
  - worklog + resume protocol
"""

from __future__ import annotations

import json
import logging
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Any

logger = logging.getLogger("reality_compiler.governance.health")


class TensionStatus(StrEnum):
    ACTIVE = "active"
    MONITORING = "monitoring"
    RESOLVED = "resolved"
    BLOCKED = "blocked"


class CanonStatus(StrEnum):
    DRAFT = "draft"
    INTEGRATED = "integrated"
    CANON = "canon"
    ARCHIVED = "archived"


class SystemDomain(StrEnum):
    CORE = "core"
    PIPELINE = "pipeline"
    MONITORING = "monitoring"
    GOVERNANCE = "governance"
    REASONING = "reasoning"
    PRESENTATION = "presentation"


@dataclass
class Invariant:
    """A system invariant that must be preserved. Mirrors ULTRAPARA core invariants."""

    name: str
    description: str
    domain: SystemDomain
    check_fn: Callable[[], bool] | None = None
    last_verified: str = ""
    is_satisfied: bool = True

    def check(self) -> bool:
        if self.check_fn:
            self.is_satisfied = self.check_fn()
        self.last_verified = datetime.now(UTC).isoformat()
        return self.is_satisfied


@dataclass
class Tension:
    """A system tension tracked in the ledger. Mirrors ULTRAPARA tension ledger."""

    id: str
    title: str
    description: str
    status: TensionStatus = TensionStatus.ACTIVE
    owner: str = ""
    next_action: str = ""
    domain: SystemDomain = SystemDomain.CORE
    created: str = ""
    updated: str = ""
    notes: str = ""


@dataclass
class CanonDocument:
    """A document in the canon/draft pipeline. Mirrors ULTRAPARA sandbox workflow."""

    name: str
    status: CanonStatus = CanonStatus.DRAFT
    domain: SystemDomain = SystemDomain.CORE
    description: str = ""
    path: str = ""
    created: str = ""
    updated: str = ""
    version: str = "0.1.0"


@dataclass
class WorklogEntry:
    """A worklog entry for session continuity. Mirrors ULTRAPARA worklog."""

    timestamp: str
    action: str
    details: str = ""
    invariants_touched: list[str] = field(default_factory=list)


@dataclass
class SystemScanResult:
    """Result of a system scan. Mirrors ULTRAPARA system scan prompt output."""

    timestamp: str
    invariants: list[dict[str, Any]]
    tensions: list[dict[str, Any]]
    invariants_satisfied: int
    invariants_total: int
    active_tensions: int
    critical_path: list[str]


class LivingSystemBrief:
    """
    The Living System Brief — context spine, invariants, tensions, critical path.
    Mirrors ULTRAPARA living-system-brief.md structure.

    Provides:
    - Canonical spine: the unchanging context
    - Core invariants (10+): rules that must never break
    - Tension ledger: tracked contradictions and their owners
    - Critical path: prioritized sequence of actions
    """

    def __init__(self, storage_path: str | Path | None = None):
        self.storage_path = Path(storage_path) if storage_path else Path("system_brief")
        self.invariants: dict[str, Invariant] = {}
        self.tensions: dict[str, Tension] = {}
        self.canon_documents: dict[str, CanonDocument] = {}
        self.worklog: list[WorklogEntry] = []
        self.critical_path: list[str] = []
        self._load()

    def add_invariant(self, invariant: Invariant) -> None:
        self.invariants[invariant.name] = invariant

    def add_tension(self, tension: Tension) -> None:
        self.tensions[tension.id] = tension

    def add_document(self, doc: CanonDocument) -> None:
        self.canon_documents[doc.name] = doc

    def log_action(
        self, action: str, details: str = "", invariants_touched: list[str] | None = None
    ) -> WorklogEntry:
        """Log an action. Mirrors ULTRAPARA worklog protocol."""
        entry = WorklogEntry(
            timestamp=datetime.now(UTC).isoformat(),
            action=action,
            details=details,
            invariants_touched=invariants_touched or [],
        )
        self.worklog.append(entry)
        if self.storage_path:
            self._save()
        return entry

    def check_all_invariants(self) -> dict[str, bool]:
        """Check all invariants. Returns {name: passed}."""
        results = {}
        for name, inv in self.invariants.items():
            results[name] = inv.check()
        return results

    def scan(self) -> SystemScanResult:
        """
        Full system scan. Mirrors ULTRAPARA system scan prompt:
        map → invariants → tensions → critical-path.
        """
        inv_results = self.check_all_invariants()
        satisfied = sum(1 for v in inv_results.values() if v)
        active_tensions = [
            t
            for t in self.tensions.values()
            if t.status in (TensionStatus.ACTIVE, TensionStatus.MONITORING)
        ]

        return SystemScanResult(
            timestamp=datetime.now(UTC).isoformat(),
            invariants=[{"name": n, "satisfied": v} for n, v in inv_results.items()],
            tensions=[asdict(t) for t in active_tensions],
            invariants_satisfied=satisfied,
            invariants_total=len(self.invariants),
            active_tensions=len(active_tensions),
            critical_path=self.critical_path,
        )

    def get_resume_context(self) -> dict[str, Any]:
        """Generate resume context. Mirrors ULTRAPARA resume protocol."""
        scan = self.scan()
        last_entry = self.worklog[-1] if self.worklog else None
        return {
            "spine": "Living System Brief — context, invariants, tensions, critical path",
            "invariants": f"{scan.invariants_satisfied}/{scan.invariants_total} satisfied",
            "tensions": f"{scan.active_tensions} active",
            "critical_path": scan.critical_path,
            "last_action": last_entry.action if last_entry else "None",
            "next_action": self.critical_path[0] if self.critical_path else "Scan system",
        }

    def promote_document(self, name: str) -> bool:
        """
        Promote a document through the canon pipeline.
        Mirrors ULTRAPARA draft→canon promotion with threshold checks.
        """
        doc = self.canon_documents.get(name)
        if not doc:
            logger.warning(f"Document '{name}' not found")
            return False

        if doc.status == CanonStatus.DRAFT:
            doc.status = CanonStatus.INTEGRATED
            self._log(f"Promoted '{name}' from draft to integrated")
            return True
        if doc.status == CanonStatus.INTEGRATED:
            doc.status = CanonStatus.CANON
            doc.version = self._bump_version(doc.version, "minor")
            self._log(f"Promoted '{name}' from integrated to canon (v{doc.version})")
            return True
        logger.warning(f"Document '{name}' is already {doc.status.value}, cannot promote")
        return False

    def _load(self) -> None:
        if not self.storage_path:
            return
        brief_path = self.storage_path / "brief.json"
        if brief_path.exists():
            try:
                with open(brief_path) as f:
                    data = json.load(f)
                for t in data.get("tensions", []):
                    t["status"] = TensionStatus(t.get("status", "active"))
                    t["domain"] = SystemDomain(t.get("domain", "core"))
                    self.tensions[t["id"]] = Tension(**t)
                for d in data.get("documents", []):
                    d["status"] = CanonStatus(d.get("status", "draft"))
                    d["domain"] = SystemDomain(d.get("domain", "core"))
                    self.canon_documents[d["name"]] = CanonDocument(**d)
                for w in data.get("worklog", []):
                    self.worklog.append(WorklogEntry(**w))
                self.critical_path = data.get("critical_path", [])
            except (OSError, json.JSONDecodeError) as e:
                logger.warning(f"Failed to load system brief: {e}")

    def _save(self) -> None:
        if not self.storage_path:
            return
        self.storage_path.mkdir(parents=True, exist_ok=True)
        try:
            data: dict[str, Any] = {
                "tensions": [asdict(t) for t in self.tensions.values()],
                "documents": [],
                "worklog": [asdict(w) for w in self.worklog],
                "critical_path": self.critical_path,
            }
            for d in self.canon_documents.values():
                dd = asdict(d)
                dd["status"] = d.status.value
                dd["domain"] = d.domain.value
                data["documents"].append(dd)
            with open(self.storage_path / "brief.json", "w") as f:
                json.dump(data, f, indent=2)
        except OSError as e:
            logger.error(f"Failed to save system brief: {e}")

    def _log(self, msg: str) -> None:
        logger.info(msg)
        self.log_action(msg)

    @staticmethod
    def _bump_version(version: str, bump_type: str = "patch") -> str:
        parts = version.split(".")
        try:
            if bump_type == "major":
                parts[0] = str(int(parts[0]) + 1)
                parts[1] = "0"
                parts[2] = "0"
            elif bump_type == "minor":
                parts[1] = str(int(parts[1]) + 1)
                parts[2] = "0"
            else:
                parts[2] = str(int(parts[2]) + 1)
            return ".".join(parts)
        except (IndexError, ValueError):
            return version


# === Built-in invariants from ULTRAPARA living-system-brief.md ===

DEFAULT_INVARIANTS: list[Invariant] = [
    Invariant(
        "Trust Reality",
        "Always trust reality over assumptions. Test empirically.",
        SystemDomain.GOVERNANCE,
    ),
    Invariant(
        "Recursive Stability",
        "Every recursive thought resolves to a stable finite object.",
        SystemDomain.CORE,
    ),
    Invariant(
        "Invariant Preservation",
        "Never break an invariant. If one breaks, immediately restore.",
        SystemDomain.GOVERNANCE,
    ),
    Invariant(
        "Autopoietic Closure",
        "The system grows itself from within. Don't force external growth.",
        SystemDomain.CORE,
    ),
    Invariant(
        "Torsion Awareness",
        "Track torsion. When it spikes, apply grounding before collapse.",
        SystemDomain.PIPELINE,
    ),
    Invariant(
        "Canon Sanity",
        "Don't promote drafts to canon prematurely. Let them sit.",
        SystemDomain.GOVERNANCE,
    ),
    Invariant(
        "No Secrets",
        "Never expose secrets or keys in code, logs, or configs.",
        SystemDomain.GOVERNANCE,
    ),
    Invariant(
        "Test Before Commit",
        "Verify with lint, typecheck, and tests before committing.",
        SystemDomain.PIPELINE,
    ),
    Invariant(
        "Minimal Commentary",
        "Code explains itself. Don't add comments unless asked.",
        SystemDomain.GOVERNANCE,
    ),
    Invariant(
        "Session Continuity",
        "Initialize every session from the Living System Brief.",
        SystemDomain.CORE,
    ),
]

DEFAULT_TENSIONS: list[Tension] = [
    Tension(
        "T-001",
        "GraphStore lacks vector search",
        "sqlite-vec integration needed for semantic graph queries",
        domain=SystemDomain.CORE,
        next_action="Evaluate sqlite-vec python bindings",
    ),
    Tension(
        "T-002",
        "No MCP HTTP transport",
        "qrft_mcp_server.py uses stdio only; SSE needed for remote connections",
        domain=SystemDomain.PIPELINE,
        next_action="Add FastMCP SSE transport",
    ),
    Tension(
        "T-003",
        "Pre-existing bugs in pipeline.py",
        "ResearchSynthesisStage was missing, Optional import missing in compiler.py",
        status=TensionStatus.RESOLVED,
        domain=SystemDomain.CORE,
    ),
    Tension(
        "T-004",
        "No property-based tests for new modules",
        "Hypothesis tests configured but not implemented for kernel, reasoning, governance",
        domain=SystemDomain.PIPELINE,
        next_action="Add @given tests",
    ),
    Tension(
        "T-005",
        "CollapseOperators untested with real field data",
        "AntiIdempotentNegation, MobiusOperator etc need validation against pipeline",
        domain=SystemDomain.REASONING,
        next_action="Integration test with TorsionTensor",
    ),
    Tension(
        "T-006",
        "ΞKernel not wired into compilation pipeline",
        "XiKernel stands alone; should feed SymbolGraph into pipeline stages",
        domain=SystemDomain.PIPELINE,
        next_action="Add kernel stage to pipeline",
    ),
    Tension(
        "T-007",
        "PLN inference engine not validated",
        "Deduction/induction/abduction formulas match K-PeTTA but untested",
        domain=SystemDomain.REASONING,
        next_action="Port K-PeTTA test cases",
    ),
    Tension(
        "T-008",
        "System health not persisted across sessions",
        "LivingSystemBrief save/load works but not wired into RealityCompiler init",
        domain=SystemDomain.CORE,
        next_action="Wire into compiler.initialize()",
    ),
]


def create_default_brief(storage_path: str | Path | None = None) -> LivingSystemBrief:
    """Create a LivingSystemBrief pre-populated with default invariants and tensions."""
    brief = LivingSystemBrief(storage_path)
    for inv in DEFAULT_INVARIANTS:
        brief.add_invariant(inv)
    for ten in DEFAULT_TENSIONS:
        brief.add_tension(ten)
    brief.critical_path = [
        "Fix pre-existing bugs (pipeline.py ResearchSynthesisStage, compiler.py Optional)",
        "Wire ΞKernel into pipeline as kernel stage",
        "Add property-based tests for all new modules",
        "Integrate CollapseOperators with TorsionTensor",
        "Add FastMCP SSE transport",
    ]
    if storage_path:
        brief._save()
    return brief
