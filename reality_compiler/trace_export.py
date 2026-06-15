"""
Trace export for RealityCompiler event streams.

Exports in-memory compilation events to JSONL and JSON formats for review,
debugging, and dashboard ingestion.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Literal

from reality_compiler.events import CompilationEvent, CompilationEventType, get_event_store
from reality_compiler.serialization import dumps_json, save_json

TraceExportFormat = Literal["jsonl", "json"]


def _event_to_dict(event: CompilationEvent) -> dict[str, Any]:
    return {
        "event_id": event.event_id,
        "event_type": event.event_type.value,
        "timestamp": event.timestamp,
        "pipeline_run_id": event.pipeline_run_id,
        "stage_name": event.stage_name,
        "input_signal": event.input_signal,
        "payload": event.payload,
        "metadata": event.metadata,
    }


def export_trace_jsonl(
    path: str | Path,
    pipeline_run_id: str | None = None,
    event_type: CompilationEventType | None = None,
) -> int:
    """Export trace events to newline-delimited JSON.

    Args:
        path: Destination JSONL file.
        pipeline_run_id: Optional filter to a single pipeline run.
        event_type: Optional filter to a single event type.

    Returns:
        Number of events written.
    """
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    events = _select_events(pipeline_run_id, event_type)
    with output_path.open("w", encoding="utf-8") as f:
        for event in events:
            f.write(dumps_json(_event_to_dict(event)) + "\n")
    return len(events)


def export_trace_json(
    path: str | Path,
    pipeline_run_id: str | None = None,
    event_type: CompilationEventType | None = None,
) -> int:
    """Export trace events to a JSON object.

    Args:
        path: Destination JSON file.
        pipeline_run_id: Optional filter to a single pipeline run.
        event_type: Optional filter to a single event type.

    Returns:
        Number of events written.
    """
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    events = _select_events(pipeline_run_id, event_type)
    payload = {
        "pipeline_run_id": pipeline_run_id,
        "event_type": event_type.value if event_type else None,
        "count": len(events),
        "events": [_event_to_dict(event) for event in events],
    }
    save_json(output_path, payload, indent=2)
    return len(events)


def export_trace(
    path: str | Path,
    fmt: TraceExportFormat = "jsonl",
    pipeline_run_id: str | None = None,
    event_type: CompilationEventType | None = None,
) -> int:
    """Export trace events using the requested format."""
    if fmt == "jsonl":
        return export_trace_jsonl(path, pipeline_run_id=pipeline_run_id, event_type=event_type)
    return export_trace_json(path, pipeline_run_id=pipeline_run_id, event_type=event_type)


def _select_events(
    pipeline_run_id: str | None,
    event_type: CompilationEventType | None,
) -> list[CompilationEvent]:
    store = get_event_store()
    if pipeline_run_id is not None:
        events = store.get_by_run_id(pipeline_run_id)
    else:
        events = store.get_all()

    if event_type is not None:
        events = [event for event in events if event.event_type == event_type]
    return events
