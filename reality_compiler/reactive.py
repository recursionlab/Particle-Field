"""
Reactive State Bridge - EventBus-backed reactive state management.
Based on kanri Pinia stores/composables pattern: defineStore, computed, $subscribe, toValue.
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from typing import Any, TypeVar

from reality_compiler.events import CompilationEventType, EventBus, get_event_bus

logger = logging.getLogger("reality_compiler.reactive")

T = TypeVar("T")


def resolve_value[T](value: T | Callable[[], T]) -> T:
    """Unwrap a ref-or-value (mirrors Vue's toValue())."""
    return value() if callable(value) else value


class ReactiveValue[T]:
    """
    A computed reactive value that lazily evaluates and fires callbacks on change.
    Mirrors Vue's computed() + watch() pattern from kanri composables.
    """

    def __init__(self, compute_fn: Callable[[], T], name: str = ""):
        self._compute_fn = compute_fn
        self._name = name or f"reactive_{id(self)}"
        self._cached: T | None = None
        self._dirty = True
        self._callbacks: list[Callable[[T, T], None]] = []
        self._subscriptions: list[dict[str, Any]] = []

    def get(self) -> T:
        """Eagerly evaluate and cache. Mirrors Vue computed() .value access."""
        if self._dirty:
            old = self._cached
            self._cached = self._compute_fn()
            self._dirty = False
            if old is not None and old != self._cached:
                for cb in self._callbacks:
                    try:
                        cb(old, self._cached)
                    except Exception as e:
                        logger.warning(f"ReactiveValue callback error: {e}")
        # After first evaluation, _cached is never None
        return self._cached if self._cached is not None else self._compute_fn()

    def invalidate(self) -> None:
        """Mark dirty. Call when upstream state changes."""
        self._dirty = True

    def on_change(self, callback: Callable[[T, T], None]) -> Callable[[], None]:
        """Register change listener. Returns unsubscribe function."""
        self._callbacks.append(callback)
        return lambda: self._callbacks.remove(callback)

    def link_event_bus(self, bus: EventBus, event_type: CompilationEventType) -> None:
        """Auto-invalidate on event bus events. Mirrors Pinia $subscribe."""
        bus.subscribe(event_type, lambda _: self.invalidate())

    @property
    def value(self) -> T:
        return self.get()

    def __repr__(self) -> str:
        return f"ReactiveValue({self._name}, dirty={self._dirty})"


class ReactiveStore:
    """
    A reactive state container with state, getters, and actions.
    Mirrors Pinia defineStore() pattern from kanri stores.

    Usage:
        store = ReactiveStore(
            state={"count": 0, "name": "hello"},
            getters={"doubled": lambda s: s["count"] * 2},
            actions={"increment": lambda s: s.update(count=s['count'] + 1)},
            name="counter",
        )
    """

    def __init__(
        self,
        state: dict[str, Any] | None = None,
        getters: dict[str, Callable[[dict[str, Any]], Any]] | None = None,
        actions: dict[str, Callable[..., Any]] | None = None,
        name: str = "",
        bus: EventBus | None = None,
    ):
        self._name = name or f"store_{id(self)}"
        self._state: dict[str, Any] = dict(state or {})
        self._getters: dict[str, ReactiveValue[Any]] = {}
        self._actions: dict[str, Callable[..., Any]] = dict(actions or {})
        self._bus = bus or get_event_bus()
        self._change_callbacks: list[Callable[[str, Any, Any], None]] = []

        # Wire getters as ReactiveValues
        if getters:
            for gname, gfn in getters.items():

                def _make_getter(fn: Callable[[dict[str, Any]], Any]) -> Callable[[], Any]:
                    return lambda: fn(self._state)

                rv = ReactiveValue(_make_getter(gfn), name=f"{name}.{gname}")
                self._getters[gname] = rv

    # --- State access ---

    def __getattr__(self, name: str) -> Any:
        if name.startswith("_"):
            raise AttributeError(name)
        if name in self._getters:
            return self._getters[name].get()
        if name in self._state:
            return self._state[name]
        raise AttributeError(f"ReactiveStore '{self._name}' has no attribute '{name}'")

    def __setattr__(self, name: str, value: Any) -> None:
        if name.startswith("_"):
            super().__setattr__(name, value)
            return
        if name in self._state:
            old = self._state[name]
            self._state[name] = value
            # Invalidate dependent getters
            for g in self._getters.values():
                g.invalidate()
            # Fire change callbacks (mirrors Pinia $subscribe deep watch)
            for cb in self._change_callbacks:
                try:
                    cb(name, old, value)
                except Exception as e:
                    logger.warning(f"Store change callback error: {e}")
            # Publish to event bus
            from reality_compiler.events import emit_event

            emit_event(
                CompilationEventType.MEMORY_ANCHORED,
                pipeline_run_id=self._name,
                payload={"key": name, "old": old, "new": value},
                bus=self._bus,
            )
            return
        super().__setattr__(name, value)

    def __getitem__(self, key: str) -> Any:
        return self.__getattr__(key)

    def __setitem__(self, key: str, value: Any) -> None:
        self.__setattr__(key, value)

    # --- Subscription ---

    def on_change(self, callback: Callable[[str, Any, Any], None]) -> Callable[[], None]:
        """
        Subscribe to all state changes. Mirrors Pinia $subscribe.
        Returns unsubscribe function.
        """
        self._change_callbacks.append(callback)
        return lambda: self._change_callbacks.remove(callback)

    # --- Actions ---

    def execute(self, action_name: str, *args: Any, **kwargs: Any) -> Any:
        """Execute a named action. Mirrors Pinia store.actionName() calls."""
        if action_name not in self._actions:
            raise ValueError(f"Action '{action_name}' not found in store '{self._name}'")
        return self._actions[action_name](self._state, *args, **kwargs)

    # --- Snapshot / Persistence ---

    def snapshot(self) -> dict[str, Any]:
        """Return a copy of current state. Mirrors Pinia $state snapshot."""
        return dict(self._state)

    def load(self, data: dict[str, Any]) -> None:
        """Load state from a snapshot. Mirrors kanri Tauri store loadSettings()."""
        for key, value in data.items():
            if key in self._state:
                self._state[key] = value
        for g in self._getters.values():
            g.invalidate()

    def __repr__(self) -> str:
        return f"ReactiveStore({self._name}, state_keys={list(self._state.keys())})"


class StoreRegistry:
    """
    Registry of named ReactiveStore instances.
    Mirrors Pinia's useStore() singleton resolution.
    """

    def __init__(self) -> None:
        self._stores: dict[str, ReactiveStore] = {}

    def register(self, store: ReactiveStore) -> None:
        self._stores[store._name] = store

    def get(self, name: str) -> ReactiveStore | None:
        return self._stores.get(name)

    def list(self) -> list[str]:
        return list(self._stores.keys())

    def snapshot_all(self) -> dict[str, dict[str, Any]]:
        return {name: store.snapshot() for name, store in self._stores.items()}

    def load_all(self, data: dict[str, dict[str, Any]]) -> None:
        for name, snapshot in data.items():
            store = self._stores.get(name)
            if store:
                store.load(snapshot)


_global_registry = StoreRegistry()


def get_store_registry() -> StoreRegistry:
    return _global_registry


def use_store(name: str) -> ReactiveStore | None:
    """Resolve a store by name. Mirrors kanri's useXxxStore() conventions."""
    return _global_registry.get(name)


def define_store(
    name: str,
    state: dict[str, Any] | None = None,
    getters: dict[str, Callable[[dict[str, Any]], Any]] | None = None,
    actions: dict[str, Callable[..., Any]] | None = None,
    bus: EventBus | None = None,
) -> ReactiveStore:
    """
    Create and register a store. Mirrors Pinia defineStore().
    Subsequent calls with the same name return the existing store.
    """
    existing = _global_registry.get(name)
    if existing:
        return existing
    store = ReactiveStore(state=state, getters=getters, actions=actions, name=name, bus=bus)
    _global_registry.register(store)
    return store


def create_default_stores(bus: EventBus | None = None) -> StoreRegistry:
    """Create and register default stores. Mirrors kanri's useTauriStore() init pattern."""
    bus = bus or get_event_bus()

    define_store(
        "settings",
        state={
            "locale": "en",
            "animations_enabled": True,
            "debug_mode": False,
            "auto_save_interval_ms": 3000,
        },
        getters={
            "is_debug": lambda s: s["debug_mode"],
        },
        actions={
            "toggle_debug": lambda s: s.update(debug_mode=not s.get("debug_mode", False)),
        },
        bus=bus,
    )

    define_store(
        "compilation",
        state={
            "pipeline_run_id": "",
            "current_stage": "",
            "status": "idle",
            "torsion": 0.0,
            "error_count": 0,
        },
        getters={
            "is_compiling": lambda s: s.get("status") == "compiling",
            "has_errors": lambda s: s.get("error_count", 0) > 0,
        },
        actions={
            "reset": lambda s: s.update(
                pipeline_run_id="", current_stage="", status="idle", torsion=0.0, error_count=0
            ),
        },
        bus=bus,
    )

    define_store(
        "layout",
        state={
            "show_help_modal": False,
            "show_torsion_panel": False,
            "sidebar_open": True,
            "theme": "dark",
        },
        getters={
            "panel_visible": lambda s: s.get("show_help_modal") or s.get("show_torsion_panel"),
        },
        actions={
            "toggle_sidebar": lambda s: s.update(sidebar_open=not s.get("sidebar_open", True)),
            "toggle_torsion_panel": lambda s: s.update(
                show_torsion_panel=not s.get("show_torsion_panel", False)
            ),
        },
        bus=bus,
    )

    return _global_registry
