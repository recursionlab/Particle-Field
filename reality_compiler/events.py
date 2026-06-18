"""
Event Sourcing for RealityCompiler - CompilationEvent model and store.
Enables full audit trail, replay, and debugging of compilation pipelines.
"""

import logging
import uuid
from collections import defaultdict
from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any

from reality_compiler.serialization import dumps_json, loads_json, to_jsonable

logger = logging.getLogger(__name__)


class CompilationEventType(Enum):
    """Types of compilation events."""

    PIPELINE_STARTED = "pipeline_started"
    STAGE_STARTED = "stage_started"
    STAGE_COMPLETED = "stage_completed"
    STAGE_FAILED = "stage_failed"
    GLITCHON_DETECTED = "glitchon_detected"
    FOLD_TRANSITION_TRIGGERED = "fold_transition_triggered"
    MEMORY_ANCHORED = "memory_anchored"
    GHOST_TRACE_STORED = "ghost_trace_stored"
    PIPELINE_COMPLETED = "pipeline_completed"
    PIPELINE_FAILED = "pipeline_failed"
    RERUN_STARTED = "rerun_started"
    BIANCHI_DEFECT = "bianchi_defect"


@dataclass
class CompilationEvent:
    """Immutable event representing a state change in the compilation pipeline."""

    event_id: str
    event_type: CompilationEventType
    timestamp: str
    pipeline_run_id: str
    stage_name: str | None = None
    input_signal: str | None = None
    payload: dict[str, Any] = field(default_factory=dict)
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_json(self) -> str:
        """Serialize event to JSON."""
        return dumps_json(self)

    @classmethod
    def from_json(cls, json_str: str) -> "CompilationEvent":
        """Deserialize event from JSON."""
        data = loads_json(json_str)
        data["event_type"] = CompilationEventType(data["event_type"])
        return cls(**data)


def _json_serializer(obj: Any) -> Any:
    """Serialize legacy event payloads with the shared JSON-safe utilities."""
    return to_jsonable(obj)


class EventBus:
    """Central event bus for the reality compiler system."""

    def __init__(self) -> None:
        self._subscribers: dict[CompilationEventType, list[Callable[..., Any]]] = defaultdict(list)

    def subscribe(self, event_type: CompilationEventType, callback: Callable[..., Any]) -> None:
        """Subscribe to a specific event type."""
        self._subscribers[event_type].append(callback)

    def publish(self, event: CompilationEvent, **kwargs: Any) -> None:
        """Publish an event to all subscribers of its type."""
        for callback in self._subscribers.get(event.event_type, []):
            try:
                callback(event, **kwargs)
            except Exception as e:
                logger.error(f"Error in event bus subscriber: {e}")


_global_event_bus = EventBus()


def get_event_bus() -> EventBus:
    """Get the global event bus instance."""
    return _global_event_bus


class LoggingSubscriber:
    """Subscriber that connects to the Event Bus to centralize all JSON-safe logging."""

    def __init__(self, logger: logging.Logger) -> None:
        self.logger = logger

    def __call__(self, event: CompilationEvent, **kwargs: Any) -> None:
        """Log the event as a JSON-safe string."""
        # event.to_json() uses the unified serialization.py utilities
        self.logger.info(event.to_json())

    def subscribe_to_all(self, bus: EventBus) -> None:
        """Subscribe this logger to all known event types on the given bus."""
        for event_type in CompilationEventType:
            bus.subscribe(event_type, self)


class EventStore:
    """
    Append-only event store for compilation events.
    Supports querying by pipeline_run_id, event_type, and time range.
    """

    def __init__(self) -> None:
        self._events: list[CompilationEvent] = []
        self._by_run_id: dict[str, list[CompilationEvent]] = defaultdict(list)
        self._by_type: dict[CompilationEventType, list[CompilationEvent]] = defaultdict(list)

    def append(self, event: CompilationEvent) -> None:
        """Append an event to the store."""
        self._events.append(event)
        self._by_run_id[event.pipeline_run_id].append(event)
        self._by_type[event.event_type].append(event)

    def get_by_run_id(self, pipeline_run_id: str) -> list[CompilationEvent]:
        """Get all events for a specific pipeline run."""
        return self._by_run_id.get(pipeline_run_id, []).copy()

    def get_by_type(self, event_type: CompilationEventType) -> list[CompilationEvent]:
        """Get all events of a specific type."""
        return self._by_type.get(event_type, []).copy()

    def get_all(self) -> list[CompilationEvent]:
        """Get all events (copy)."""
        return self._events.copy()

    def get_latest(
        self, pipeline_run_id: str, event_type: CompilationEventType
    ) -> CompilationEvent | None:
        """Get the latest event of a specific type for a pipeline run."""
        events = [e for e in self._by_run_id.get(pipeline_run_id, []) if e.event_type == event_type]
        return events[-1] if events else None

    def clear(self) -> None:
        """Clear all events (for testing)."""
        self._events.clear()
        self._by_run_id.clear()
        self._by_type.clear()

    def __len__(self) -> int:
        return len(self._events)

    def __iter__(self) -> Iterator[CompilationEvent]:
        return iter(self._events)


# Global event store instance
_global_event_store: EventStore | None = None


def get_event_store() -> EventStore:
    """Get the global event store instance."""
    global _global_event_store
    if _global_event_store is None:
        _global_event_store = EventStore()
    return _global_event_store


def set_event_store(store: EventStore) -> None:
    """Set the global event store instance (for testing)."""
    global _global_event_store
    _global_event_store = store


def emit_event(
    event_type: CompilationEventType,
    pipeline_run_id: str,
    stage_name: str | None = None,
    input_signal: str | None = None,
    payload: dict[str, Any] | None = None,
    metadata: dict[str, Any] | None = None,
    bus: EventBus | None = None,
    **kwargs: Any,
) -> CompilationEvent:
    """Emit a compilation event to the global event store."""
    event = CompilationEvent(
        event_id=str(uuid.uuid4()),
        event_type=event_type,
        timestamp=datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        pipeline_run_id=pipeline_run_id,
        stage_name=stage_name,
        input_signal=input_signal,
        payload=payload or {},
        metadata=metadata or {},
    )
    get_event_store().append(event)
    (bus or get_event_bus()).publish(event, **kwargs)
    return event


class CompilationReplayer:
    """
    Replay compilation from event store.
    Enables debugging, analysis, and reconstruction of pipeline state.
    """

    def __init__(self, event_store: EventStore | None = None):
        self.event_store = event_store or get_event_store()

    def replay_pipeline(self, pipeline_run_id: str) -> list[CompilationEvent]:
        """Get all events for a pipeline run in order."""
        return self.event_store.get_by_run_id(pipeline_run_id)

    def get_stage_timings(self, pipeline_run_id: str) -> dict[str, float]:
        """Calculate duration of each stage in seconds."""
        events = self.replay_pipeline(pipeline_run_id)
        stage_starts: dict[str, datetime] = {}
        stage_durations: dict[str, float] = {}

        for event in events:
            if (
                event.event_type == CompilationEventType.STAGE_STARTED
                and event.stage_name is not None
            ):
                stage_starts[event.stage_name] = datetime.fromisoformat(
                    event.timestamp.replace("Z", "+00:00")
                )
            elif (
                event.event_type == CompilationEventType.STAGE_COMPLETED
                and event.stage_name is not None
                and event.stage_name in stage_starts
            ):
                start = stage_starts[event.stage_name]
                end = datetime.fromisoformat(event.timestamp.replace("Z", "+00:00"))
                stage_durations[event.stage_name] = (end - start).total_seconds()

        return stage_durations

    def get_failed_stages(self, pipeline_run_id: str) -> list[str]:
        """Get list of stages that failed."""
        events = self.replay_pipeline(pipeline_run_id)
        return [
            e.stage_name
            for e in events
            if e.event_type == CompilationEventType.STAGE_FAILED and e.stage_name is not None
        ]

    def get_glitchon_events(self, pipeline_run_id: str) -> list[CompilationEvent]:
        """Get all glitchon-related events for a pipeline run."""
        events = self.replay_pipeline(pipeline_run_id)
        return [
            e
            for e in events
            if e.event_type
            in (
                CompilationEventType.GLITCHON_DETECTED,
                CompilationEventType.FOLD_TRANSITION_TRIGGERED,
            )
        ]

    def reconstruct_state_at_stage(self, pipeline_run_id: str, target_stage: str) -> dict[str, Any]:
        """
        Reconstruct pipeline state at a specific stage by replaying events.
        Returns the payload from the STAGE_COMPLETED event for that stage.
        """
        events = self.replay_pipeline(pipeline_run_id)
        for event in events:
            if (
                event.event_type == CompilationEventType.STAGE_COMPLETED
                and event.stage_name == target_stage
            ):
                return event.payload.copy()
        return {}

    def get_pipeline_summary(self, pipeline_run_id: str) -> dict[str, Any]:
        """Get a summary of the pipeline run."""
        events = self.replay_pipeline(pipeline_run_id)
        if not events:
            return {"error": "No events found for pipeline run"}

        start_event = events[0]
        end_events = [
            e
            for e in events
            if e.event_type
            in (CompilationEventType.PIPELINE_COMPLETED, CompilationEventType.PIPELINE_FAILED)
        ]
        end_event = end_events[-1] if end_events else None

        stage_timings = self.get_stage_timings(pipeline_run_id)
        failed_stages = self.get_failed_stages(pipeline_run_id)
        glitchon_events = self.get_glitchon_events(pipeline_run_id)

        return {
            "pipeline_run_id": pipeline_run_id,
            "started_at": start_event.timestamp,
            "completed_at": end_event.timestamp if end_event else None,
            "status": "completed"
            if end_event and end_event.event_type == CompilationEventType.PIPELINE_COMPLETED
            else "failed"
            if end_event
            else "in_progress",
            "total_stages": len(
                [e for e in events if e.event_type == CompilationEventType.STAGE_COMPLETED]
            ),
            "failed_stages": failed_stages,
            "stage_timings_seconds": stage_timings,
            "glitchon_count": len(glitchon_events),
            "total_duration_seconds": (
                (
                    datetime.fromisoformat(end_event.timestamp.replace("Z", "+00:00"))
                    - datetime.fromisoformat(start_event.timestamp.replace("Z", "+00:00"))
                ).total_seconds()
                if end_event
                else None
            ),
        }


# Convenience function for pipeline stages
def emit_stage_event(
    pipeline_run_id: str,
    stage_name: str,
    event_type: CompilationEventType,
    input_signal: str | None = None,
    payload: dict[str, Any] | None = None,
    metadata: dict[str, Any] | None = None,
    bus: EventBus | None = None,
    **kwargs: Any,
) -> CompilationEvent:
    """Emit a stage-specific event."""
    return emit_event(
        event_type=event_type,
        pipeline_run_id=pipeline_run_id,
        stage_name=stage_name,
        input_signal=input_signal,
        payload=payload,
        metadata=metadata,
        bus=bus,
        **kwargs,
    )
