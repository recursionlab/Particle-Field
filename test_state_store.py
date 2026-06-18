"""
Tests for SQLite-backed RealityCompiler state.
"""

from __future__ import annotations

import asyncio
from pathlib import Path

from reality_compiler.state import AsyncStateStore


def test_sqlite_state_store_persists_anchor_ghost_and_run(tmp_path: Path) -> None:
    """State store should persist anchors, ghosts, runs, and metrics."""

    async def _test():
        store = AsyncStateStore(str(tmp_path / "state.db"))
        await store.initialize()
        try:
            await store.save_anchor("anchor-1", {"1_Tag": "test"})
            await store.save_ghost("ghost-1", {"trace_id": "ghost-1", "message": "collapse"})
            await store.save_run("run-1", {"input_signal": "test"}, {"Summary": "compiled"})
            await store.save_metric("run-1", "Still_Whirl_AIRSS", 0.75, {"score": "bounded"})

            anchor = await store.get_anchor("anchor-1")
            assert anchor == {"1_Tag": "test"}
            ghost = await store.get_ghost("ghost-1")
            assert ghost["trace_id"] == "ghost-1"
            run = await store.get_run("run-1")
            assert run["result"]["Summary"] == "compiled"
            metrics = await store.list_metrics("run-1")
            assert metrics[0]["value"] == 0.75
        finally:
            await store.aclose()

    asyncio.run(_test())


def test_sqlite_state_store_reset(tmp_path: Path) -> None:
    """Reset should clear all persisted tables."""

    async def _test():
        store = AsyncStateStore(str(tmp_path / "state.db"))
        await store.initialize()
        try:
            await store.save_anchor("anchor-1", {"1_Tag": "test"})
            await store.save_ghost("ghost-1", {"trace_id": "ghost-1"})
            await store.save_run("run-1", {}, {})
            await store.save_metric("run-1", "x", 1.0, {})

            await store.reset()

            assert await store.list_anchors() == []
            assert await store.list_ghosts() == []
            assert await store.get_run("run-1") is None
            assert await store.list_metrics("run-1") == []
        finally:
            await store.aclose()

    asyncio.run(_test())
