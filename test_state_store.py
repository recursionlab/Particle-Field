"""
Tests for SQLite-backed RealityCompiler state.
"""

from __future__ import annotations

from pathlib import Path

from reality_compiler.state import SQLiteStateStore


def test_sqlite_state_store_persists_anchor_ghost_and_run(tmp_path: Path) -> None:
    """State store should persist anchors, ghosts, runs, and metrics."""
    store = SQLiteStateStore(tmp_path / "state.db")
    try:
        store.save_anchor("anchor-1", {"1_Tag": "test"})
        store.save_ghost("ghost-1", {"trace_id": "ghost-1", "message": "collapse"})
        store.save_run("run-1", {"input_signal": "test"}, {"Summary": "compiled"})
        store.save_metric("run-1", "Still_Whirl_AIRSS", 0.75, {"score": "bounded"})

        assert store.get_anchor("anchor-1") == {"1_Tag": "test"}
        assert store.get_ghost("ghost-1")["trace_id"] == "ghost-1"
        assert store.get_run("run-1")["result"]["Summary"] == "compiled"
        assert store.list_metrics("run-1")[0]["value"] == 0.75
    finally:
        store.close()


def test_sqlite_state_store_reset(tmp_path: Path) -> None:
    """Reset should clear all persisted tables."""
    store = SQLiteStateStore(tmp_path / "state.db")
    try:
        store.save_anchor("anchor-1", {"1_Tag": "test"})
        store.save_ghost("ghost-1", {"trace_id": "ghost-1"})
        store.save_run("run-1", {}, {})
        store.save_metric("run-1", "x", 1.0, {})

        store.reset()

        assert store.list_anchors() == []
        assert store.list_ghosts() == []
        assert store.get_run("run-1") is None
        assert store.list_metrics("run-1") == []
    finally:
        store.close()
