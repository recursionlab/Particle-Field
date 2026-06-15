"""
Tests for trace export.
"""

from __future__ import annotations

from pathlib import Path

from reality_compiler.events import CompilationEventType, EventStore, emit_event, set_event_store
from reality_compiler.serialization import loads_json
from reality_compiler.trace_export import export_trace_json, export_trace_jsonl


def test_trace_export_jsonl_filters_by_run(tmp_path: Path) -> None:
    """Trace export should write selected run events to JSONL."""
    store = EventStore()
    set_event_store(store)
    try:
        emit_event(CompilationEventType.PIPELINE_STARTED, "run-a")
        emit_event(CompilationEventType.PIPELINE_STARTED, "run-b")
        emit_event(CompilationEventType.PIPELINE_COMPLETED, "run-a")

        path = tmp_path / "trace.jsonl"
        count = export_trace_jsonl(path, pipeline_run_id="run-a")

        lines = path.read_text(encoding="utf-8").strip().splitlines()
        assert count == 2
        assert len(lines) == 2
        assert [loads_json(line)["pipeline_run_id"] for line in lines] == ["run-a", "run-a"]
    finally:
        store.clear()
        set_event_store(EventStore())


def test_trace_export_json_filters_by_event_type(tmp_path: Path) -> None:
    """Trace export should write selected event types to JSON."""
    store = EventStore()
    set_event_store(store)
    try:
        emit_event(CompilationEventType.PIPELINE_STARTED, "run-a")
        emit_event(CompilationEventType.STAGE_STARTED, "run-a", stage_name="stage")
        emit_event(CompilationEventType.PIPELINE_COMPLETED, "run-a")

        path = tmp_path / "trace.json"
        count = export_trace_json(path, event_type=CompilationEventType.PIPELINE_STARTED)

        payload = loads_json(path.read_text(encoding="utf-8"))
        assert count == 1
        assert payload["count"] == 1
        assert payload["events"][0]["event_type"] == "pipeline_started"
    finally:
        store.clear()
        set_event_store(EventStore())
