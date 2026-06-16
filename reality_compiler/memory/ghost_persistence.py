"""
GhostTrace Persistence Layer - Enhanced memory engine for compilation residues.
Based on Hyperagent memory_engine.py patterns + MetaStructural shadow codex.
"""

from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from pathlib import Path
from typing import Any

logger = logging.getLogger("reality_compiler.memory.ghost_persistence")


class GhostCategory(StrEnum):
    """Categories for ghost trace classification."""

    COLLAPSE = "collapse"  # RecursiveCollapse residue
    GLITCHON = "glitchon"  # Glitchon detection residue
    LACUNON = "lacunon"  # Lacunon (missing) excitation
    LEARNINGS = "learnings"  # Hyperagent-style learnings
    HANDOFF = "handoff"  # Session handoff documents
    OBSERVATION = "observation"  # Runtime observations
    SYNTHESIS = "synthesis"  # Synthesis outputs
    STEERING = "steering"  # Steering directives
    EPIPLEXITY = "epiplexity"  # Epiplexity estimates
    CODE_LOG = "code_log"  # Shadow codex log entries


@dataclass
class GhostTraceEntry:
    """Single ghost trace entry with metadata."""

    trace_id: str
    category: GhostCategory
    content: str
    metadata: dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    lacunon_charge: float = 0.0
    torsion_entropy: float = 0.0
    parent_id: str | None = None
    lineage: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> GhostTraceEntry:
        return cls(**data)


class GhostPersistenceStore:
    """
    Persistent storage for ghost traces using local filesystem.
    Mirrors Hyperagent's .hyperagent/memory/ hierarchy pattern
    and MetaStructural's shadow codex database pattern.
    """

    def __init__(self, storage_path: str | Path = ".ghost_traces"):
        self.storage_path = Path(storage_path)
        self._index: dict[str, list[dict[str, Any]]] = {}
        self._ensure_directories()

    def _ensure_directories(self) -> None:
        """Create storage directory hierarchy mirroring Hyperagent pattern."""
        categories = [c.value for c in GhostCategory]
        for cat in categories:
            dir_path = self.storage_path / cat
            dir_path.mkdir(parents=True, exist_ok=True)

        # Trace archive for full entries
        (self.storage_path / "archive").mkdir(parents=True, exist_ok=True)

        # Load or create index
        index_path = self.storage_path / "index.json"
        if index_path.exists():
            try:
                with open(index_path) as f:
                    self._index = json.load(f)
            except (OSError, json.JSONDecodeError):
                self._index = {}
        else:
            self._index = {c.value: [] for c in GhostCategory}
            self._save_index()

    def _save_index(self) -> None:
        """Persist index to disk."""
        index_path = self.storage_path / "index.json"
        try:
            with open(index_path, "w") as f:
                json.dump(self._index, f, indent=2)
        except OSError as e:
            logger.error(f"Failed to save ghost trace index: {e}")

    def store(self, entry: GhostTraceEntry) -> str:
        """Store a ghost trace entry and return its trace_id."""
        # Write entry to archive
        archive_path = self.storage_path / "archive" / f"{entry.trace_id}.json"
        try:
            with open(archive_path, "w") as f:
                json.dump(entry.to_dict(), f, indent=2)
        except OSError as e:
            logger.error(f"Failed to store ghost trace {entry.trace_id}: {e}")
            return entry.trace_id

        # Also store in category directory for quick access
        cat_path = self.storage_path / entry.category.value / f"{entry.trace_id}.json"
        try:
            with open(cat_path, "w") as f:
                json.dump(entry.to_dict(), f, indent=2)
        except OSError:
            pass  # Category copy is optional

        # Update index
        if entry.category.value not in self._index:
            self._index[entry.category.value] = []
        self._index[entry.category.value].append(
            {
                "trace_id": entry.trace_id,
                "category": entry.category.value,
                "timestamp": entry.timestamp,
                "lacunon_charge": entry.lacunon_charge,
                "torsion_entropy": entry.torsion_entropy,
            }
        )
        self._save_index()

        logger.debug(f"Ghost trace stored: {entry.trace_id} ({entry.category.value})")
        return entry.trace_id

    def retrieve(self, trace_id: str) -> GhostTraceEntry | None:
        """Retrieve a ghost trace by trace_id."""
        archive_path = self.storage_path / "archive" / f"{trace_id}.json"
        if not archive_path.exists():
            return None
        try:
            with open(archive_path) as f:
                return GhostTraceEntry.from_dict(json.load(f))
        except (OSError, json.JSONDecodeError) as e:
            logger.error(f"Failed to retrieve ghost trace {trace_id}: {e}")
            return None

    def list_by_category(self, category: GhostCategory, limit: int = 10) -> list[dict[str, Any]]:
        """List ghost trace metadata by category."""
        entries = self._index.get(category.value, [])
        return sorted(entries, key=lambda e: e["timestamp"], reverse=True)[:limit]

    def list_recent(self, limit: int = 20) -> list[dict[str, Any]]:
        """List recent ghost trace metadata across all categories."""
        all_entries = []
        for cat_entries in self._index.values():
            all_entries.extend(cat_entries)
        return sorted(all_entries, key=lambda e: e["timestamp"], reverse=True)[:limit]

    def get_statistics(self) -> dict[str, Any]:
        """Get storage statistics."""
        stats: dict[str, Any] = {"total_entries": 0, "by_category": {}}
        for category, entries in self._index.items():
            stats["by_category"][category] = len(entries)
            stats["total_entries"] += len(entries)
        return stats

    def clear(self, category: GhostCategory | None = None) -> None:
        """Clear ghost traces (optionally by category)."""
        if category:
            self._index[category.value] = []
        else:
            self._index = {c.value: [] for c in GhostCategory}
        self._save_index()


class MemoryBank:
    """
    Hyperagent-inspired memory bank with learnings, handoffs, observations, ideas.
    Categorized memory that persists across sessions.
    """

    def __init__(self, storage_path: str | Path = ".memory_bank"):
        self.storage_path = Path(storage_path)
        self._memory_index: dict[str, list[dict[str, Any]]] = {}
        self._ensure_directories()

    def _ensure_directories(self) -> None:
        categories = ["learnings", "handoffs", "observations", "ideas"]
        for cat in categories:
            dir_path = self.storage_path / cat
            dir_path.mkdir(parents=True, exist_ok=True)

        index_path = self.storage_path / "index.json"
        if index_path.exists():
            try:
                with open(index_path) as f:
                    self._memory_index = json.load(f)
            except (OSError, json.JSONDecodeError):
                self._memory_index = {}
        else:
            self._memory_index = {c: [] for c in categories}
            self._save_index()

    def _save_index(self) -> None:
        index_path = self.storage_path / "index.json"
        try:
            with open(index_path, "w") as f:
                json.dump(self._memory_index, f, indent=2)
        except OSError as e:
            logger.error(f"Failed to save memory bank index: {e}")

    def remember(self, key: str, content: str, category: str = "learnings") -> str:
        """Store a memory entry (mirrors Hyperagent remember() function)."""
        valid = ["learnings", "handoffs", "observations", "ideas"]
        if category not in valid:
            raise ValueError(f"Invalid category. Must be one of: {', '.join(valid)}")

        timestamp = datetime.now(UTC).strftime("%Y-%m-%d_%H-%M-%S")
        entry_id = f"{timestamp}_{key.replace(' ', '_').replace('/', '_')}"
        filename = f"{entry_id}.json"
        filepath = self.storage_path / category / filename

        entry = {
            "key": key,
            "content": content,
            "category": category,
            "timestamp": datetime.now(UTC).isoformat(),
            "entry_id": entry_id,
        }

        try:
            with open(filepath, "w") as f:
                json.dump(entry, f, indent=2)
        except OSError as e:
            logger.error(f"Failed to store memory entry: {e}")
            return ""

        if category not in self._memory_index:
            self._memory_index[category] = []
        self._memory_index[category].append(
            {
                "key": key,
                "entry_id": entry_id,
                "timestamp": entry["timestamp"],
            }
        )
        self._save_index()

        return entry_id

    def recall(self, category: str, limit: int = 5) -> list[dict[str, Any]]:
        """Recall recent memory entries from a category."""
        entries = self._memory_index.get(category, [])
        recent = sorted(entries, key=lambda e: e["timestamp"], reverse=True)[:limit]
        results = []
        for e in recent:
            filepath = self.storage_path / category / f"{e['entry_id']}.json"
            if filepath.exists():
                try:
                    with open(filepath) as f:
                        results.append(json.load(f))
                except (OSError, json.JSONDecodeError):
                    pass
        return results

    def handoff(
        self,
        summary: str,
        next_steps: str,
        blockers: str = "",
        context_files: list[str] | None = None,
    ) -> str:
        """Create a handoff document (mirrors Hyperagent handoff() function)."""
        if context_files is None:
            context_files = []

        timestamp = datetime.now(UTC).strftime("%Y-%m-%d_%H-%M-%S")
        handoff_id = f"handoff_{timestamp}"

        content = f"""Summary: {summary}
Next Steps: {next_steps}
Blockers: {blockers if blockers else "None reported"}
Context Files: {", ".join(context_files) if context_files else "None specified"}
"""

        return self.remember(handoff_id, content, category="handoffs")


# Singleton instances
_ghost_store: GhostPersistenceStore | None = None
_memory_bank: MemoryBank | None = None


def get_ghost_store(storage_path: str | Path = ".ghost_traces") -> GhostPersistenceStore:
    """Get or create the global GhostPersistenceStore singleton."""
    global _ghost_store
    if _ghost_store is None:
        _ghost_store = GhostPersistenceStore(storage_path)
    return _ghost_store


def get_memory_bank(storage_path: str | Path = ".memory_bank") -> MemoryBank:
    """Get or create the global MemoryBank singleton."""
    global _memory_bank
    if _memory_bank is None:
        _memory_bank = MemoryBank(storage_path)
    return _memory_bank
