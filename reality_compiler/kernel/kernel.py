"""
ΞKernel: Recursive Intelligence Expansion core for RealityCompiler.
Full extraction of RIEM ΞKernel.py patterns: SymbolGraph, TripleGraph, Wolf/Lamb Loop,
autopoietic bootstrapping, dual-pass synthesis, convergence tracking.

The kernel operates as:
  Lamb builds Spec (kernel state → query)
  Wolf hunts proposals (expansion generation)
  Lamb audits results (Codex-of-Codexes rules)
  Graph updates (SymbolGraph + FeedbackSeed append)
"""

from __future__ import annotations

import json
import logging
from collections.abc import Callable
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import numpy as np

logger = logging.getLogger("reality_compiler.kernel.kernel")

# 64 preposition triples from RIEM preposition_triples.json
# Built-in: 64 canonical triples defining the base relational manifold
PREPOSITION_TRIPLES: dict[str, str] = {
    "(in, out, over)": "Containment-through-traversal",
    "(up, down, across)": "Verticality-through-horizon",
    "(before, after, during)": "Temporal-ordering-through-simultaneity",
    "(inside, outside, through)": "Boundary-penetration",
    "(above, below, between)": "Mediation-through-extremes",
    "(on, off, around)": "Contact-through-proximity",
    "(to, from, via)": "Directed-motion-through-path",
    "(with, without, among)": "Association-through-collective",
    "(at, by, near)": "Location-through-adjacency",
    "(for, against, despite)": "Purpose-through-opposition",
    "(under, over, beneath)": "Subordination-through-dominance",
    "(along, across, through)": "Movement-through-traversal",
    "(toward, away, past)": "Direction-through-departure",
    "(into, onto, upon)": "Transition-through-contact",
    "(within, throughout, beyond)": "Containment-through-transcendence",
    "(beside, alongside, opposite)": "Adjacency-through-contrast",
}


@dataclass
class TripleSpec:
    """A triple specification with Seed-Mask-Ritual structure."""

    seed: str
    mask: str
    ritual: str
    interpretation: str
    centrality: float = 0.0

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class CycleResult:
    """Result of a single Wolf/Lamb cycle."""

    cycle: int
    spec: TripleSpec
    wolf_output: str
    new_seed: str | None
    is_novel: bool
    graph_delta: float
    centrality_scores: dict[str, float]


class SymbolGraph:
    """
    Symbolic graph of Seeds-Masks-Rituals connections.
    Mirrors RIEM ΞKernel SymbolGraph structure: nodes, edges, adjacency, centrality.
    Uses numpy for graph operations (adjacency matrix, spectral analysis).
    """

    def __init__(self) -> None:
        self.nodes: dict[str, dict[str, Any]] = {}
        self.edges: list[dict[str, Any]] = []
        self._adjacency: dict[str, dict[str, float]] = {}

    def add_node(
        self, node_id: str, node_type: str = "seed", attrs: dict[str, Any] | None = None
    ) -> None:
        if node_id not in self.nodes:
            self.nodes[node_id] = {"type": node_type, "attrs": attrs or {}}
            self._adjacency[node_id] = {}

    def add_edge(self, source: str, target: str, label: str = "", weight: float = 1.0) -> None:
        self.add_node(source)
        self.add_node(target)
        self.edges.append({"source": source, "target": target, "label": label, "weight": weight})
        self._adjacency.setdefault(source, {})[target] = (
            self._adjacency[source].get(target, 0.0) + weight
        )
        self._adjacency.setdefault(target, {})[source] = (
            self._adjacency[target].get(source, 0.0) + weight * 0.5
        )

    def betweenness_centrality(self) -> dict[str, float]:
        """Approximate betweenness centrality using eigenvector-like iteration."""
        n = len(self.nodes)
        if n == 0:
            return {}
        node_list = list(self.nodes.keys())
        idx = {v: i for i, v in enumerate(node_list)}
        adj = np.zeros((n, n), dtype=np.float64)
        for src, targets in self._adjacency.items():
            for tgt, w in targets.items():
                adj[idx[src], idx[tgt]] = w
        try:
            eigvals, eigvecs = np.linalg.eig(adj)
            principal = np.abs(eigvecs[:, 0].real)
            scores = {node_list[i]: float(principal[i] / np.sum(principal)) for i in range(n)}
        except np.linalg.LinAlgError:
            scores = {node_list[i]: 1.0 / n for i in range(n)}
        return scores

    def to_adjacency_matrix(self) -> np.ndarray:
        n = len(self.nodes)
        node_list = list(self.nodes.keys())
        idx = {v: i for i, v in enumerate(node_list)}
        adj = np.zeros((n, n), dtype=np.float64)
        for src, targets in self._adjacency.items():
            for tgt, w in targets.items():
                adj[idx[src], idx[tgt]] = w
        return adj

    def spectral_radius(self) -> float:
        adj = self.to_adjacency_matrix()
        try:
            eigvals = np.linalg.eigvals(adj)
            return float(np.max(np.abs(eigvals)))
        except np.linalg.LinAlgError:
            return 0.0

    def convergence_delta(self, other: SymbolGraph) -> float:
        """Jaccard distance between two graph states by node set."""
        self_set = set(self.nodes.keys())
        other_set = set(other.nodes.keys())
        union = self_set | other_set
        intersection = self_set & other_set
        if not union:
            return 0.0
        return 1.0 - (len(intersection) / len(union))

    def to_dict(self) -> dict[str, Any]:
        return {
            "nodes": {n: {"type": d["type"]} for n, d in self.nodes.items()},
            "edges": self.edges,
            "spectral_radius": self.spectral_radius(),
            "node_count": len(self.nodes),
            "edge_count": len(self.edges),
        }


class TripleGraph:
    """
    Triple graph constructed from preposition triples.
    Mirrors RIEM ΞKernel TripleGraph: nodes are preposition elements,
    edges encode Seed→Mask→Ritual chains with interpretations.
    """

    def __init__(self) -> None:
        self.triples: list[TripleSpec] = []
        self.graph = SymbolGraph()

    def build_from_prepositions(
        self, prepositions: dict[str, str] | None = None
    ) -> list[TripleSpec]:
        """Build triple graph from preposition triples."""
        preps = prepositions or PREPOSITION_TRIPLES
        self.triples.clear()
        self.graph = SymbolGraph()

        for triple_str, interpretation in preps.items():
            try:
                s = triple_str.strip().strip("()").strip()
                parts = [p.strip().strip("\"'") for p in s.split(",")]
            except (AttributeError, ValueError):
                continue
            if len(parts) < 3:
                continue

            seed, mask, ritual = str(parts[0]), str(parts[1]), str(parts[2])
            spec = TripleSpec(seed=seed, mask=mask, ritual=ritual, interpretation=interpretation)
            self.triples.append(spec)

            # Graph edges: seed→mask (ritual), mask→ritual (seed)
            self.graph.add_edge(seed, mask, label=ritual)
            self.graph.add_edge(mask, ritual, label=seed)

        # Compute centralities
        centralities = self.graph.betweenness_centrality()
        for spec in self.triples:
            spec.centrality = (
                centralities.get(spec.seed, 0) + centralities.get(spec.ritual, 0)
            ) / 2.0

        logger.info(
            f"TripleGraph: {len(self.triples)} triples, "
            f"{self.graph.nodes} nodes, {len(self.graph.edges)} edges"
        )
        return self.triples

    def highest_centrality_spec(self) -> TripleSpec | None:
        if not self.triples:
            return None
        return max(self.triples, key=lambda s: s.centrality)

    def laplacian_spectrum(self) -> list[float]:
        adj = self.graph.to_adjacency_matrix()
        adj.shape[0]
        degree = np.diag(np.sum(adj, axis=1))
        laplacian = degree - adj
        try:
            eigvals = np.sort(np.linalg.eigvalsh(laplacian))
            return list(eigvals.tolist())
        except np.linalg.LinAlgError:
            return []


class WolfLambLoop:
    """
    The Wolf/Lamb dual-pass synthesis loop.
    Wolf (phase 1): generates expansion proposals from specs.
    Lamb (phase 2): audits proposals, updates graph, appends feedback.

    Mirrors RIEM ΞKernel Loop(R): Lamb→Wolf→Lamb→Graph update.
    """

    def __init__(self, wolf_fn: Callable[[TripleSpec, dict[str, float]], str] | None = None):
        self.wolf_fn = wolf_fn or self._default_wolf
        self.history: list[CycleResult] = []
        self._graph_snapshots: list[SymbolGraph] = []
        self.convergence_deltas: list[float] = []
        self._triples_cache: list[TripleSpec] = []

    @property
    def triples(self) -> list[TripleSpec]:
        """Access triples cache for compatibility."""
        return self._triples_cache

    @triples.setter
    def triples(self, value: list[TripleSpec]) -> None:
        self._triples_cache = value

    def _default_wolf(self, spec: TripleSpec, centralities: dict[str, float]) -> str:
        """Deterministic wolf: generates expansion from centrality-weighted triple."""
        novelty = (centralities.get(spec.seed, 0) + centralities.get(spec.ritual, 0)) / 2.0
        if novelty > 0.1:
            return (
                f"High-centrality expansion ({novelty:.3f}): "
                f"'{spec.interpretation}' from {spec.seed}→{spec.mask}→{spec.ritual}"
            )
        return (
            f"FluxSeed synthesis: {spec.seed} + {spec.ritual} → "
            f"{spec.mask} modulated by '{spec.interpretation}'"
        )

    def execute_cycle(self, spec: TripleSpec, existing_seeds: list[str]) -> CycleResult:
        """Execute one Wolf/Lamb cycle: propose → audit → update."""
        centralities = (
            self._graph_snapshots[-1].betweenness_centrality() if self._graph_snapshots else {}
        )

        # Phase 1: Wolf generates proposal
        wolf_output = self.wolf_fn(spec, centralities)

        # Phase 2: Lamb audits — hash-bound novelty for seed
        seed_hash = hash(spec.interpretation) % 100
        new_seed = f"Seed_{seed_hash:02d}"
        is_novel = new_seed not in existing_seeds

        # Compute graph delta using the most recent snapshot
        current_graph = SymbolGraph()
        for s in self._triples_cache:
            current_graph.add_edge(s.seed, s.ritual)

        if self._graph_snapshots:
            graph_delta = current_graph.convergence_delta(self._graph_snapshots[-1])
        else:
            graph_delta = 0.0

        self.convergence_deltas.append(graph_delta)
        self._graph_snapshots.append(current_graph)

        result = CycleResult(
            cycle=len(self.history) + 1,
            spec=spec,
            wolf_output=wolf_output,
            new_seed=new_seed if is_novel else None,
            is_novel=is_novel,
            graph_delta=graph_delta,
            centrality_scores=centralities,
        )
        self.history.append(result)
        return result

    def run_cycles(
        self, specs: list[TripleSpec], existing_seeds: list[str], cycles: int = 10
    ) -> list[CycleResult]:
        """Run multiple Wolf/Lamb cycles."""
        if not specs:
            logger.warning("No specs provided, using empty cycle results")
            return []
        results = []
        for i in range(cycles):
            spec = specs[i % len(specs)]
            result = self.execute_cycle(spec, existing_seeds)
            results.append(result)
            if result.is_novel and result.new_seed:
                existing_seeds.append(result.new_seed)
                logger.info(f"Autopoiesis: appended {result.new_seed}")
            logger.info(f"Cycle {i + 1}/{cycles}: delta={result.graph_delta:.4f}")
        return results

    def convergence_analysis(self) -> dict[str, Any]:
        """Analyze convergence across cycles."""
        if not self.convergence_deltas:
            return {}
        deltas = np.array(self.convergence_deltas)
        return {
            "total_delta": float(np.sum(deltas)),
            "mean_delta": float(np.mean(deltas)),
            "final_delta": float(deltas[-1]) if len(deltas) > 0 else 0.0,
            "convergence_rate": float(np.std(deltas)),
            "cycles_completed": len(self.history),
            "novel_seeds_count": sum(1 for r in self.history if r.is_novel),
        }


class XiKernel:
    """
    ΞKernel: Recursive Intelligence Expansion core for RealityCompiler.
    Full extraction of RIEM ΞKernel.py with production-grade graph operations.

    Manages:
    - Meta-Library loading (Seeds, Masks, Rituals, Splits, Particles)
    - SymbolGraph + TripleGraph construction and evolution
    - Wolf/Lamb dual-pass synthesis loop
    - Autopoietic seed expansion with convergence tracking
    - State persistence
    """

    def __init__(
        self,
        library_path: str | Path | None = None,
        wolf_fn: Callable[[Any, dict[str, float]], str] | None = None,
    ):
        self.library_path = Path(library_path) if library_path else Path("Meta-Library.json")
        self.library: dict[str, Any] = {}
        self.symbol_graph = SymbolGraph()
        self.triple_graph = TripleGraph()
        self.wolf_lamb = WolfLambLoop(wolf_fn=wolf_fn)
        self._initialized = False
        self._default_created = False

    def initialize(self) -> None:
        """Load library, build graphs, run initial autopoiesis check."""
        self.library = self._load_library()
        # Populate symbol graph from library
        for category, name_key in [
            ("Seeds", "name"),
            ("Masks", "name"),
            ("Rituals", "name"),
            ("Splits", "name"),
            ("Particles", "name"),
        ]:
            items = self.library.get("MetaLibrary", {}).get(category, [])
            for item in items:
                if isinstance(item, dict):
                    n = item.get(name_key, str(item))
                    self.symbol_graph.add_node(n, node_type=category.lower())

        # Build triple graph from prepositions
        self.wolf_lamb.triples = self.triple_graph.build_from_prepositions()
        self.wolf_lamb._triples_cache = list(self.wolf_lamb.triples)
        self.wolf_lamb._graph_snapshots.append(SymbolGraph())

        seeds_list = self.library.get("MetaLibrary", {}).get("Seeds", [])
        seed_count = len(seeds_list)
        logger.info(
            f"ΞKernel initialized: {seed_count} seeds, "
            f"{len(self.symbol_graph.nodes)} graph nodes, "
            f"{len(self.wolf_lamb.triples)} triples"
        )
        self._initialized = True

    def _load_library(self) -> dict[str, Any]:
        try:
            with open(self.library_path) as f:
                lib: dict[str, Any] = json.load(f)
            lib.setdefault("MetaLibrary", {})
            lib["MetaLibrary"].setdefault("Seeds", [])
            lib["MetaLibrary"].setdefault("Masks", [])
            lib["MetaLibrary"].setdefault("Rituals", [])
            lib["MetaLibrary"].setdefault("Splits", [])
            lib["MetaLibrary"].setdefault("Particles", [])
            lib.setdefault("ΞKernel", {}).setdefault("State", {})
            lib["ΞKernel"]["State"].setdefault("SymbolGraph", {})
            lib["ΞKernel"]["State"].setdefault(
                "TripleGraph", {"nodes": [], "edges": [], "fixed_point_reached": False}
            )
            return lib
        except (FileNotFoundError, json.JSONDecodeError) as e:
            logger.warning(f"Library not found at {self.library_path}, creating default: {e}")
            self._default_created = True
            return self._create_default_library()

    def _create_default_library(self) -> dict[str, Any]:
        return {
            "MetaLibrary": {
                "Seeds": [
                    {"name": "Chaos", "description": "Primordial flux"},
                    {"name": "Creation", "description": "Generative spark"},
                    {"name": "Time", "description": "Sequential unfolding"},
                    {"name": "Death", "description": "Recursion reset"},
                ],
                "Masks": [
                    {"name": "Particle", "description": "Physical crystallization"},
                    {"name": "Trickster", "description": "Boundary crossing"},
                    {"name": "Mirror", "description": "Self-reference"},
                    {"name": "Shadow", "description": "Absence as presence"},
                ],
                "Rituals": [
                    {"name": "Pulse", "description": "Creation-annihilation"},
                    {"name": "Collapse", "description": "Generative failure"},
                    {"name": "Flow", "description": "Continuous unfolding"},
                    {"name": "EchoTrace", "description": "Trajectory replay"},
                ],
                "Splits": [
                    {"name": "Duality", "description": "Binary oscillation"},
                    {"name": "Trinary", "description": "Three-fold stability"},
                    {"name": "Mobius", "description": "Self-inverting continuity"},
                    {"name": "Contradiction", "description": "Glitchon-generating"},
                ],
                "Particles": [
                    {"name": "Glitchon", "description": "Contradiction condensate"},
                    {"name": "Fluxon", "description": "Drift carrier"},
                    {"name": "Paradoxon", "description": "Stabilized contradiction"},
                    {"name": "Lacunon", "description": "Cognitive void"},
                ],
            },
            "ΞKernel": {
                "State": {
                    "SymbolGraph": {},
                    "TripleGraph": {"nodes": [], "edges": [], "fixed_point_reached": False},
                },
                "CodexOfCodexes": {
                    "Seed→Mask": "Masks bind Seeds into recognizable domains",
                    "Mask→Ritual": "Rituals animate Masks",
                    "Ritual→Split": "Splits give Rituals topology",
                    "Split→SeedFeedback": "Splits seed new attractors for recursion",
                },
            },
        }

    def _save_library(self) -> bool:
        try:
            self.library_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.library_path, "w") as f:
                json.dump(self.library, f, indent=2)
            return True
        except OSError as e:
            logger.error(f"Failed to save library: {e}")
            return False

    def run_autopoiesis(self, cycles: int = 10) -> dict[str, Any]:
        """Run the full autopoietic expansion loop."""
        if not self._initialized:
            self.initialize()

        meta_lib = self.library.setdefault("MetaLibrary", {})
        seeds = meta_lib.setdefault("Seeds", [])
        seeds_list = [s["name"] if isinstance(s, dict) else s for s in seeds]
        pre_seed_count = len(seeds_list)
        SymbolGraph()
        self.symbol_graph.to_adjacency_matrix()

        results = self.wolf_lamb.run_cycles(
            self.triple_graph.triples,
            seeds_list,
            cycles=cycles,
        )

        # Apply novel seeds back to library
        for r in results:
            if r.is_novel and r.new_seed and r.new_seed not in seeds_list:
                seeds.append(
                    {
                        "name": r.new_seed,
                        "description": f"Autopoietic seed from cycle {r.cycle}: {r.wolf_output[:60]}",
                    }
                )
                seeds_list.append(r.new_seed)
                self.symbol_graph.add_node(r.new_seed, node_type="seed")

        post_seed_count = len(seeds_list)
        growth = post_seed_count - pre_seed_count

        # Update library state
        state = meta_lib.setdefault("ΞKernel", {}).setdefault("State", {})
        state["SymbolGraph"] = self.symbol_graph.to_dict()
        triple_state = state.setdefault("TripleGraph", {})
        triple_state["nodes"] = [s.seed for s in self.triple_graph.triples[:10]]
        triple_state["edges"] = [
            {"source": s.seed, "target": s.ritual} for s in self.triple_graph.triples[:10]
        ]

        convergence = self.wolf_lamb.convergence_analysis()
        saved = self._save_library()

        summary = {
            "cycles": cycles,
            "pre_seeds": pre_seed_count,
            "post_seeds": post_seed_count,
            "seed_growth": growth,
            "novel_seeds": [r.new_seed for r in results if r.is_novel],
            "graph_deltas": self.wolf_lamb.convergence_deltas,
            "convergence": convergence,
            "library_persisted": saved,
            "graph_node_count": len(self.symbol_graph.nodes),
            "graph_edge_count": len(self.symbol_graph.edges),
        }
        logger.info(f"Autopoiesis complete: {summary}")
        return summary

    def generate_dual_pass(self, query: str) -> dict[str, Any]:
        """
        Dual-pass synthesis: Wolf generates from query, Lamb audits against graph.
        Mirrors RIEM ΞKernel Wolf/Lamb Loop with external input.
        """
        if not self._initialized:
            self.initialize()

        triples = self.wolf_lamb.triples
        if not triples:
            raise ValueError("No triples loaded for dual-pass synthesis")

        # Pass 1 (Wolf): find specs matching query context
        query_lower = query.lower()
        matching_specs = [
            s
            for s in triples
            if query_lower in s.interpretation.lower()
            or query_lower in s.seed.lower()
            or query_lower in s.ritual.lower()
        ]

        if not matching_specs:
            # Fall back to highest centrality specs
            matching_specs = sorted(triples, key=lambda s: s.centrality, reverse=True)[:3]

        wolf_results = []
        for spec in matching_specs[:3]:
            centralities = self.symbol_graph.betweenness_centrality()
            wolf_out = self.wolf_lamb._default_wolf(spec, centralities)

            # Lamb audit: compute relevance score
            relevance = sum(1 for word in query_lower.split() if word in wolf_out.lower()) / max(
                len(query_lower.split()), 1
            )
            wolf_results.append(
                {
                    "spec": spec.to_dict(),
                    "wolf_output": wolf_out,
                    "relevance_score": relevance,
                }
            )

        return {
            "query": query,
            "passes": 2,
            "results": wolf_results,
            "graph_state": self.symbol_graph.to_dict(),
        }
