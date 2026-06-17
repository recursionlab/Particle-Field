"""
SQLite-backed state store for RealityCompiler.

This is the first shared persistence layer for compiler state, MCP state,
dashboard state, and extension UI state. It intentionally starts small but
schema-first so future integrations do not invent separate state formats.
"""

from __future__ import annotations

import contextlib
import logging
import sqlite3
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any, cast

import aiosqlite
import numpy as np
import sqlite_vec

from reality_compiler.serialization import dumps_json, loads_json

logger = logging.getLogger(__name__)


class CrystallizationDecay:
    """
    Manages relational weight pruning for memory anchors based on salience decay.
    """

    def __init__(self, decay_rate: float = 0.05):
        self.decay_rate = decay_rate

    def calculate_salience(self, weight: float, iterations: int) -> float:
        """Compute decayed weight after N processing cycles."""
        return float(weight * np.exp(-self.decay_rate * iterations))


class AsyncStateStore:
    """
    SQLite-backed persistence for the ARC Memory Lattice.
    Anchors at ψ-toroidal frequency ω_osc=1/(2π·42).
    """

    def __init__(self, db_path: str):
        # Ensure all state files are anchored in the data/ directory
        path = Path(db_path)
        if not path.is_absolute():
            parts = path.parts
            if parts[0] not in ("data", "."):
                path = Path("data") / path
        self.db_path = str(path)
        self.omega_osc = 1.0 / (2 * 3.14159 * 42)
        self.decay_engine = CrystallizationDecay()
        self.torsion_registry = TorsionRegistry(self.db_path)

    @contextlib.asynccontextmanager
    async def connection(self) -> AsyncIterator[aiosqlite.Connection]:
        """Resource management context for DB connections."""
        async with aiosqlite.connect(self.db_path) as db:
            yield db

    async def initialize(self) -> None:
        async with self.connection() as db:
            # Ensure directory exists
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)

            # Load sqlite-vec extension for local vector search
            await db.enable_load_extension(True)
            await db.execute("SELECT load_extension(?)", (sqlite_vec.loadable_path(),))
            await db.enable_load_extension(False)

            # WAL mode ensures three-rail reversibility during high-torsion events
            await db.execute("PRAGMA journal_mode=WAL")
            await db.execute("PRAGMA synchronous=NORMAL")
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS anchors (
                    id TEXT PRIMARY KEY,
                    tag TEXT,
                    track REAL,
                    relate TEXT,
                    locate TEXT,
                    payload TEXT,
                    torsion_residue TEXT,
                    eigensheaf TEXT,
                    residue REAL DEFAULT 0.0,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            # Ensure new columns exist (for backward compatibility with existing databases)
            try:
                await db.execute("ALTER TABLE anchors ADD COLUMN torsion_residue TEXT")
            except Exception:
                pass
            try:
                await db.execute("ALTER TABLE anchors ADD COLUMN eigensheaf TEXT")
            except Exception:
                pass
            # Persist complete compilation runs for historical auditing
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS runs (
                    id TEXT PRIMARY KEY,
                    request_json TEXT,
                    result_json TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            # Local Vector Table (Replacement for pgvector)
            await db.execute(
                """
                CREATE VIRTUAL TABLE IF NOT EXISTS chunks_vec USING vec0(
                    anchor_id TEXT PRIMARY KEY,
                    embedding float[1536]
                )
                """
            )
            await db.commit()
        await self.torsion_registry.initialize()

    async def save_anchor(self, anchor_id: str, data: dict[str, Any]) -> None:
        async with self.connection() as db:
            # Move memory lattice from volatile RAM to persistent SQLite anchor.
            json_payload = dumps_json(data)

            # Extract dedicated vector columns for analysis
            torsion = data.get("torsion_residue") or data.get("6_TorsionResidue")
            eigensheaf = data.get("eigensheaf")

            async with db.cursor() as cursor:
                await cursor.execute(
                    "INSERT OR REPLACE INTO anchors (id, tag, track, relate, locate, payload, torsion_residue, eigensheaf) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                    (
                        anchor_id,
                        data.get("1_Tag"),
                        data.get("2_Track"),
                        str(data.get("3_Relate")),
                        data.get("4_Locate"),
                        json_payload,
                        dumps_json(torsion) if torsion is not None else None,
                        dumps_json(eigensheaf) if eigensheaf is not None else None,
                    ),
                )
            await db.commit()

    async def save_event(self, event: dict[str, Any]) -> None:
        async with self.connection() as db:
            async with db.cursor() as cursor:
                await cursor.execute(
                    "INSERT INTO events (pipeline_run_id, event_type, stage_name, input_signal, payload_json, metadata_json) VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        event.get("pipeline_run_id"),
                        event.get("event_type"),
                        event.get("stage_name"),
                        event.get("input_signal"),
                        dumps_json(event.get("payload", {})),
                        dumps_json(event.get("metadata", {})),
                    ),
                )
            await db.commit()

    async def save_run(self, run_id: str, request: dict[str, Any], result: dict[str, Any]) -> None:
        """Persists a complete compilation run with request/result context."""
        async with self.connection() as db:
            await db.execute(
                "INSERT OR REPLACE INTO runs (id, request_json, result_json) VALUES (?, ?, ?)",
                (run_id, dumps_json(request), dumps_json(result)),
            )
            await db.commit()

    async def get_anchor(self, anchor_id: str) -> dict[str, Any] | None:
        """Retrieves a persistent anchor from the SQLite store."""
        async with self.connection() as db:  # type: aiosqlite.Connection
            cursor = await db.execute("SELECT payload FROM anchors WHERE id = ?", (anchor_id,))
            row = await cursor.fetchone()
            if row:
                return cast(dict[str, Any], loads_json(row[0]))
            return None

    async def list_anchors(self, limit: int = 100) -> list[dict[str, Any]]:
        """Lists the last N persistent anchors."""
        async with self.connection() as db:  # type: aiosqlite.Connection
            cursor = await db.execute(
                "SELECT payload FROM anchors ORDER BY timestamp DESC LIMIT ?", (limit,)
            )
            rows = await cursor.fetchall()
            return [cast(dict[str, Any], loads_json(row[0])) for row in rows]

    async def search_similar_anchors(
        self, query_vector: list[float], limit: int = 5
    ) -> list[dict[str, Any]]:
        """
        Retrieves similar anchors using vector similarity search in chunks_vec.
        Returns joined metadata from the anchors table.
        """
        async with self.connection() as db:  # type: aiosqlite.Connection
            # Ensure extension is loaded for the similarity search
            await db.enable_load_extension(True)
            await db.execute("SELECT load_extension(?)", (sqlite_vec.loadable_path(),))

            cursor = await db.execute(
                """
                SELECT a.payload, v.distance
                FROM chunks_vec v
                JOIN anchors a ON v.anchor_id = a.id
                WHERE v.embedding MATCH ? AND k = ?
                ORDER BY distance
                """,
                (sqlite_vec.serialize_float32(query_vector), limit),
            )
            rows = await cursor.fetchall()
            return [{**loads_json(row[0]), "search_distance": row[1]} for row in rows]

    async def prune_anchors(self, threshold: float) -> None:
        """Stigmergic Pheromone Decay: Evaporate weights and prune below resonance threshold."""
        async with self.connection() as db:  # type: aiosqlite.Connection
            # Insights that aren't reinforced 'evaporate' from the state.
            await db.execute("UPDATE anchors SET track = track * 0.95")
            await db.execute("DELETE FROM anchors WHERE track < ?", (threshold,))
            await db.commit()
            logger.info("Stigmergic Pheromone Decay applied. Pruned anchors below %s.", threshold)


class TorsionRegistry:
    """
    Manages persistence of Clifford residue signatures (torsion spine) to SQLite.
    Anchors at ψ-toroidal frequency ω_osc=1/(2π·42).
    """

    def __init__(self, db_path: str):
        self.db_path = db_path
        self.omega_osc = 1.0 / (2 * 3.14159 * 42)

    async def initialize(self) -> None:
        async with aiosqlite.connect(self.db_path) as db:  # type: aiosqlite.Connection
            # WAL mode ensures three-rail reversibility during high-torsion events
            await db.execute("PRAGMA journal_mode=WAL")
            await db.execute("PRAGMA synchronous=NORMAL")
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS anchors (
                    id TEXT PRIMARY KEY,
                    tag TEXT,
                    track REAL,
                    relate TEXT,
                    locate TEXT,
                    payload TEXT,
                    torsion_residue TEXT,
                    eigensheaf TEXT,
                    residue REAL DEFAULT 0.0,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS events (
                    id TEXT PRIMARY KEY,
                    pipeline_run_id TEXT NOT NULL,
                    event_type TEXT NOT NULL,
                    stage_name TEXT,
                    input_signal TEXT,
                    payload_json TEXT NOT NULL,
                    metadata_json TEXT NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS torsion_residues (
                    id TEXT PRIMARY KEY,
                    residue_data TEXT NOT NULL, -- Storing numpy array as JSON list
                    context_json TEXT NOT NULL,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            await db.commit()

    async def save_residue(
        self, residue_id: str, residue_array: np.ndarray, context: dict[str, Any]
    ) -> None:
        """Persists a single torsion residue (numpy array) with its context."""
        async with aiosqlite.connect(self.db_path) as db:  # type: aiosqlite.Connection
            await db.execute(
                "INSERT OR REPLACE INTO torsion_residues (id, residue_data, context_json) VALUES (?, ?, ?)",
                (
                    residue_id,
                    dumps_json(residue_array.tolist()),  # Convert numpy array to list for JSON
                    dumps_json(context),
                ),
            )
            await db.commit()
            logger.debug("Torsion residue saved: %s", residue_id)

    async def get_residue(self, residue_id: str) -> tuple[np.ndarray, dict[str, Any]] | None:
        """Retrieves a torsion residue and its context."""
        async with aiosqlite.connect(self.db_path) as db:  # type: aiosqlite.Connection
            cursor = await db.execute(
                "SELECT residue_data, context_json FROM torsion_residues WHERE id = ?",
                (residue_id,),
            )
            row = await cursor.fetchone()
            if row:
                residue_array = np.array(loads_json(cast(str, row[0])))
                context = loads_json(row[1])
                return residue_array, context
            return None

    async def prune_residues(self, max_residues: int, decay_factor: float = 0.1) -> int:
        """Prunes oldest torsion residues if count exceeds max_residues."""
        async with aiosqlite.connect(self.db_path) as db:  # type: aiosqlite.Connection
            cursor = await db.execute("SELECT COUNT(*) FROM torsion_residues")
            row = await cursor.fetchone()
            count = row[0] if row else 0
            if count > max_residues:
                prune_count = int(count * decay_factor)
                await db.execute(
                    "DELETE FROM torsion_residues WHERE id IN (SELECT id FROM torsion_residues ORDER BY timestamp ASC LIMIT ?)",
                    (prune_count,),
                )
                await db.commit()
                logger.info("TorsionRegistry: Pruned %d residues.", prune_count)
                return prune_count
            await db.commit()
            return 0


SCHEMA_VERSION = 1


class SQLiteStateStore:
    """Small SQLite adapter for anchors, ghost traces, runs, and metrics."""

    def __init__(self, db_path: str | Path = "reality_state.db") -> None:
        path = Path(db_path)
        if not path.is_absolute() and not str(path).startswith("data/"):
            path = Path("data") / path
        self.db_path = path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(str(self.db_path))
        self.conn.row_factory = sqlite3.Row
        self._initialize_schema()

    def initialize(self) -> None:
        """Parity method for AsyncStateStore initialization."""
        pass

    def connection(self) -> sqlite3.Connection:
        return self.conn

    def _initialize_schema(self) -> None:
        self.conn.executescript(
            """
            PRAGMA journal_mode=WAL;
            CREATE TABLE IF NOT EXISTS anchors (
                id TEXT PRIMARY KEY,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS ghost_traces (
                id TEXT PRIMARY KEY,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS runs (
                id TEXT PRIMARY KEY,
                request_json TEXT NOT NULL,
                result_json TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS metrics (
                id TEXT PRIMARY KEY,
                run_id TEXT NOT NULL,
                name TEXT NOT NULL,
                value REAL NOT NULL,
                evidence_json TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS events (
                id TEXT PRIMARY KEY,
                pipeline_run_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                stage_name TEXT,
                input_signal TEXT,
                payload_json TEXT NOT NULL,
                metadata_json TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS schema_meta (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            );
            """
        )
        self._ensure_schema_meta()
        self.conn.commit()

    def _ensure_schema_meta(self) -> None:
        row = self.conn.execute(
            "SELECT value FROM schema_meta WHERE key = 'schema_version'"
        ).fetchone()
        if row is None:
            self.conn.execute(
                "INSERT INTO schema_meta(key, value) VALUES ('schema_version', ?)",
                (str(SCHEMA_VERSION),),
            )
            return
        assert row is not None, "Schema version must exist or be created."
        stored_version = int(row["value"])
        if stored_version != SCHEMA_VERSION:
            raise RuntimeError(
                f"Unsupported RealityCompiler state schema version {stored_version}; expected {SCHEMA_VERSION}. "
                "Back up the database, then reset or migrate state."
            )

    def save_anchor(self, anchor_id: str, payload: dict[str, Any]) -> None:
        self._upsert("anchors", anchor_id, payload)

    def prune_anchors(self, max_anchors: int, decay_factor: float = 0.1) -> int:
        """Prunes low-priority anchors from the store to manage entropy bloat."""
        row = self.conn.execute("SELECT COUNT(*) FROM anchors").fetchone()
        count = row[0] if row else 0
        if count > max_anchors:
            prune_count = int(count * decay_factor)
            self.conn.execute(
                "DELETE FROM anchors WHERE id IN (SELECT id FROM anchors ORDER BY created_at ASC LIMIT ?)",
                (prune_count,),
            )
            self.conn.commit()
            return prune_count
        return 0

    def get_anchor(self, anchor_id: str) -> dict[str, Any] | None:
        return self._get("anchors", anchor_id)

    def list_anchors(self, limit: int = 100) -> list[dict[str, Any]]:
        return self._list("anchors", limit)

    def save_ghost(self, trace_id: str, payload: dict[str, Any]) -> None:
        self._upsert("ghost_traces", trace_id, payload)

    def get_ghost(self, trace_id: str) -> dict[str, Any] | None:
        return self._get("ghost_traces", trace_id)

    def list_ghosts(self, limit: int = 100) -> list[dict[str, Any]]:
        return self._list("ghost_traces", limit)

    def save_run(self, run_id: str, request: dict[str, Any], result: dict[str, Any]) -> None:
        """Persists a complete compilation run with request/result context."""
        self.conn.execute(
            "INSERT OR REPLACE INTO runs(id, request_json, result_json) VALUES (?, ?, ?)",
            (
                run_id,
                dumps_json(request),
                dumps_json(result),
            ),
        )
        self.conn.commit()

    def get_run(self, run_id: str) -> dict[str, Any] | None:
        row = self.conn.execute("SELECT * FROM runs WHERE id = ?", (run_id,)).fetchone()
        if row is None:
            return None
        return {
            "id": row["id"],
            "request": loads_json(row["request_json"]),
            "result": loads_json(row["result_json"]),
            "created_at": row["created_at"],
        }

    def save_event(self, event: dict[str, Any]) -> None:
        event_id = str(
            event.get("event_id")
            or f"evt-{event.get('pipeline_run_id', 'unknown')}-{len(self.list_events(event.get('pipeline_run_id')))}"
        )
        self.conn.execute(
            """
            INSERT OR REPLACE INTO events(id, pipeline_run_id, event_type, stage_name, input_signal, payload_json, metadata_json)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                event_id,
                str(event.get("pipeline_run_id", "")),
                str(event.get("event_type", "unknown")),
                event.get("stage_name"),
                event.get("input_signal"),
                dumps_json(event.get("payload", {})),
                dumps_json(event.get("metadata", {})),
            ),
        )
        self.conn.commit()

    def list_events(
        self, pipeline_run_id: str | None = None, limit: int = 1000
    ) -> list[dict[str, Any]]:
        if pipeline_run_id:
            rows = self.conn.execute(
                "SELECT * FROM events WHERE pipeline_run_id = ? ORDER BY created_at LIMIT ?",
                (pipeline_run_id, limit),
            ).fetchall()
        else:
            rows = self.conn.execute(
                "SELECT * FROM events ORDER BY created_at LIMIT ?", (limit,)
            ).fetchall()
        return [
            {
                "id": row["id"],
                "event_id": row["id"],
                "pipeline_run_id": row["pipeline_run_id"],
                "event_type": row["event_type"],
                "stage_name": row["stage_name"],
                "input_signal": row["input_signal"],
                "payload": loads_json(row["payload_json"]),
                "metadata": loads_json(row["metadata_json"]),
                "created_at": row["created_at"],
            }
            for row in rows
        ]

    def save_metric(self, run_id: str, name: str, value: float, evidence: dict[str, Any]) -> None:
        metric_id = f"{run_id}:{name}"
        self.conn.execute(
            """
            INSERT OR REPLACE INTO metrics(id, run_id, name, value, evidence_json)
            VALUES (?, ?, ?, ?, ?)
            """,
            (metric_id, run_id, name, value, dumps_json(evidence)),
        )
        self.conn.commit()

    def list_metrics(self, run_id: str) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            "SELECT * FROM metrics WHERE run_id = ? ORDER BY created_at",
            (run_id,),
        ).fetchall()
        return [
            {
                "id": row["id"],
                "run_id": row["run_id"],
                "name": row["name"],
                "value": row["value"],
                "evidence": loads_json(row["evidence_json"]),
                "created_at": row["created_at"],
            }
            for row in rows
        ]

    def reset(self) -> None:
        for table in ("metrics", "events", "runs", "ghost_traces", "anchors"):
            self.conn.execute(f"DELETE FROM {table}")
        self.conn.execute(
            "INSERT OR REPLACE INTO schema_meta(key, value) VALUES ('schema_version', ?)",
            (str(SCHEMA_VERSION),),
        )
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    def _upsert(self, table: str, key: str, payload: dict[str, Any]) -> None:
        self.conn.execute(
            f"INSERT OR REPLACE INTO {table}(id, payload_json) VALUES (?, ?)",
            (key, dumps_json(payload)),
        )
        self.conn.commit()

    def _get(self, table: str, key: str) -> dict[str, Any] | None:
        row = self.conn.execute(
            f"SELECT * FROM {table} WHERE id = ?",
            (key,),
        ).fetchone()
        if row is None:
            return None
        return cast(dict[str, Any], loads_json(row["payload_json"]))

    def _list(self, table: str, limit: int) -> list[dict[str, Any]]:
        rows = self.conn.execute(
            f"SELECT * FROM {table} ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
        return [loads_json(row["payload_json"]) for row in rows]
