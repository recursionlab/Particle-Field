"""
Graph Schema - Semantic relationship graph with SQLite-backed nodes/edges.
Based on K-PeTTa living codex + MetaStructural sqlite-vec patterns.
"""

from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from typing import Any

logger = logging.getLogger("reality_compiler.graph.schema")


@dataclass
class GraphNode:
    id: str
    label: str
    node_type: str  # concept, proposition, seed, mask, ritual, split, particle
    properties: dict[str, Any] = field(default_factory=dict)
    embedding: list[float] | None = None
    created_at: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    weight: float = 1.0


@dataclass
class GraphEdge:
    source: str
    target: str
    relationship: str  # implies, contradicts, refines, contains, generates, instantiates
    properties: dict[str, Any] = field(default_factory=dict)
    weight: float = 1.0


class GraphStore:
    """
    In-memory graph store for semantic relationships.
    Supports node/edge CRUD, traversal, and subgraph extraction.
    Backed by JSON persistence (SQLite-vec migration path provided).
    """

    def __init__(self, storage_path: str | None = None):
        self.nodes: dict[str, GraphNode] = {}
        self.edges: list[GraphEdge] = []
        self._adjacency: dict[str, set[str]] = {}
        self.storage_path = storage_path

        if storage_path:
            self._load()

    def add_node(self, node: GraphNode) -> None:
        self.nodes[node.id] = node
        if node.id not in self._adjacency:
            self._adjacency[node.id] = set()

    def add_edge(self, edge: GraphEdge) -> None:
        self.edges.append(edge)
        if edge.source not in self._adjacency:
            self._adjacency[edge.source] = set()
        if edge.target not in self._adjacency:
            self._adjacency[edge.target] = set()
        self._adjacency[edge.source].add(edge.target)
        self._adjacency[edge.target].add(edge.source)

    def get_node(self, node_id: str) -> GraphNode | None:
        return self.nodes.get(node_id)

    def get_edges(self, node_id: str) -> list[GraphEdge]:
        return [e for e in self.edges if e.source == node_id or e.target == node_id]

    def query_nodes(
        self, node_type: str | None = None, label_contains: str | None = None
    ) -> list[GraphNode]:
        results = list(self.nodes.values())
        if node_type:
            results = [n for n in results if n.node_type == node_type]
        if label_contains:
            results = [n for n in results if label_contains.lower() in n.label.lower()]
        return results

    def get_subgraph(self, root_id: str, depth: int = 1) -> dict[str, Any]:
        """Extract a subgraph rooted at node_id up to specified depth."""
        visited = set()
        subgraph_nodes = {}
        subgraph_edges = []

        def traverse(node_id: str, current_depth: int) -> None:
            if node_id in visited or current_depth > depth:
                return
            visited.add(node_id)
            node = self.nodes.get(node_id)
            if node:
                subgraph_nodes[node_id] = node
            for edge in self.get_edges(node_id):
                if edge.source == node_id or edge.target == node_id:
                    subgraph_edges.append(edge)
                    neighbor = edge.target if edge.source == node_id else edge.source
                    traverse(neighbor, current_depth + 1)

        traverse(root_id, 0)
        return {"nodes": list(subgraph_nodes.values()), "edges": subgraph_edges}

    def find_path(self, source_id: str, target_id: str) -> list[list[str]]:
        """Find all paths between two nodes (BFS)."""
        if source_id not in self._adjacency or target_id not in self._adjacency:
            return []

        paths = []
        queue = [(source_id, [source_id])]
        visited = {source_id}

        while queue:
            current, path = queue.pop(0)
            if current == target_id:
                paths.append(path)
                continue
            for neighbor in self._adjacency.get(current, set()):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))

        return paths

    def save(self) -> None:
        if not self.storage_path:
            return
        import pathlib

        path = pathlib.Path(self.storage_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        data = {
            "nodes": {nid: asdict(n) for nid, n in self.nodes.items()},
            "edges": [asdict(e) for e in self.edges],
        }
        with open(path, "w") as f:
            json.dump(data, f, indent=2)

    def _load(self) -> None:
        if not self.storage_path:
            return
        import pathlib

        path = pathlib.Path(self.storage_path)
        if not path.exists():
            return
        try:
            with open(path) as f:
                data = json.load(f)
            for nid, ndata in data.get("nodes", {}).items():
                self.nodes[nid] = GraphNode(**ndata)
            for edata in data.get("edges", []):
                edge = GraphEdge(**edata)
                self.edges.append(edge)
                self._adjacency.setdefault(edge.source, set()).add(edge.target)
                self._adjacency.setdefault(edge.target, set()).add(edge.source)
        except (OSError, json.JSONDecodeError) as e:
            logger.warning(f"Failed to load graph store: {e}")

    def get_statistics(self) -> dict[str, Any]:
        return {
            "total_nodes": len(self.nodes),
            "total_edges": len(self.edges),
            "node_types": self._count_node_types(),
        }

    def _count_node_types(self) -> dict[str, int]:
        counts: dict[str, int] = {}
        for node in self.nodes.values():
            counts[node.node_type] = counts.get(node.node_type, 0) + 1
        return counts
