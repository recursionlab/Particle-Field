#!/usr/bin/env python3
"""
QRFT Typed Algebra Implementation – Python Engine
Implements the full OFTM + Particle System specification with strict
separation: vectors = coordinates, semantics = typed graph rules.
"""

from __future__ import annotations

from typing import (
    Literal,
    TypedDict,
)

import numpy as np

# ----------------------------------------------------------------------
# 0. Primitive numeric types
# ----------------------------------------------------------------------
Scalar = float
Vector4 = np.ndarray  # shape (4,)
VectorN = np.ndarray  # shape (n,)
MatrixN = np.ndarray  # shape (n, n)

# ----------------------------------------------------------------------
# 1. Semantic types
# ----------------------------------------------------------------------
NodeType = Literal["concept", "claim", "relation", "contradiction", "operator"]
EdgeType = Literal["supports", "contradicts", "derives", "composes", "transforms"]
ParticleCategory = Literal[
    "epistemic",
    "ontic",
    "semantic",
    "morphic",
    "paradox",
    "lacuna",
    "flow",
    "collapse",
]


# ----------------------------------------------------------------------
# 2. Core data structures
# ----------------------------------------------------------------------
class Concept(TypedDict):
    id: str
    label: str
    node_type: NodeType
    vector: Vector4
    negated: bool


class Relation(TypedDict):
    source: str
    target: str
    edge_type: EdgeType
    weight: float


class SemanticState(TypedDict):
    concepts: dict[str, Concept]
    relations: list[Relation]
    entropy: float
    curvature: float
    stability: float
    step: int


class Particle(TypedDict):
    id: str
    symbol: str
    category: ParticleCategory
    vector: Vector4
    torsion: float
    alignment: float
    entropy: float
    stability: float


# ----------------------------------------------------------------------
# 4. Shared math utilities
# ----------------------------------------------------------------------
def l2_distance(a: Vector4, b: Vector4) -> float:
    """Euclidean distance between two 4-D vectors."""
    return float(np.linalg.norm(a - b))


def cosine_distance(a: Vector4, b: Vector4) -> float:
    """1 - cosine similarity (so 0 = identical, 2 = opposite)."""
    dot = float(np.dot(a, b))
    norm_a = float(np.linalg.norm(a))
    norm_b = float(np.linalg.norm(b))
    if norm_a == 0 or norm_b == 0:
        return 1.0
    return 1.0 - (dot / (norm_a * norm_b))


def normalize(v: Vector4) -> Vector4:
    """Return a unit-length copy of v."""
    norm = float(np.linalg.norm(v))
    if norm == 0:
        return v.copy()
    return v / norm


def clamp(x: float, lo: float = -1.0, hi: float = 1.0) -> float:
    """Clamp x to the interval [lo, hi]."""
    return max(lo, min(hi, x))


# ----------------------------------------------------------------------
# 5. Semantic operators
# ----------------------------------------------------------------------
def distinction(
    state: SemanticState,
    entropy_threshold: float = 0.6,
    max_concepts: int = 25,
) -> SemanticState:
    """Δ: Split high-entropy concepts into typed subnodes (structural only)."""
    concepts = dict(state["concepts"])
    relations = list(state["relations"])
    new_concepts: dict[str, Concept] = {}
    id_counter = max(int(c["id"][1:]) for c in concepts.values()) + 1 if concepts else 0

    for cid, c in concepts.items():
        if c["vector"][2] > entropy_threshold and not c["negated"]:
            if len(new_concepts) + 2 > max_concepts:
                continue
            v = c["vector"]
            # Split into two children with reduced entropy
            id_a = f"c{id_counter}"
            id_b = f"c{id_counter + 1}"
            id_counter += 2
            new_concepts[id_a] = {
                "id": id_a,
                "label": c["label"] + ".a",
                "node_type": "concept",
                "vector": np.array([v[0] + 0.05, v[1] + 0.02, v[2] - 0.25, v[3] + 0.03]),
                "negated": False,
            }
            new_concepts[id_b] = {
                "id": id_b,
                "label": c["label"] + ".b",
                "node_type": "concept",
                "vector": np.array([v[0] - 0.05, v[1] - 0.02, v[2] - 0.25, v[3] + 0.03]),
                "negated": False,
            }
            relations.append(
                {"source": id_a, "target": id_b, "edge_type": "derives", "weight": 1.0}
            )
        else:
            new_concepts[cid] = c

    return {
        "concepts": new_concepts,
        "relations": relations,
        "entropy": state["entropy"],
        "curvature": state["curvature"],
        "stability": state["stability"],
        "step": state["step"],
    }


def recursion(state: SemanticState, transform_w: MatrixN, b: VectorN) -> SemanticState:
    """Ξ: Apply linear transformation to all concept vectors."""
    concepts = dict(state["concepts"])
    for cid, c in concepts.items():
        v = c["vector"]
        new_v = transform_w @ v + b
        concepts[cid] = {**c, "vector": new_v}
    return {**state, "concepts": concepts}


def semantic_negate(
    state: SemanticState,
    concept_id: str,
    contradiction_map: dict[str, str],
) -> Concept | None:
    """¬: Rule-based semantic negation (NOT geometric -v)."""
    if concept_id not in state["concepts"]:
        return None
    state["concepts"][concept_id]
    if concept_id in contradiction_map:
        target_id = contradiction_map[concept_id]
        if target_id in state["concepts"]:
            return state["concepts"][target_id]
    # No rule mapping exists – return None per contract
    return None


def counterfactual(
    state: SemanticState,
    concept_id: str,
    contradiction_map: dict[str, str],
) -> SemanticState:
    """Generate a rule-based alternative concept if allowed."""
    if concept_id not in state["concepts"]:
        return state
    c = state["concepts"][concept_id]
    if len(state["concepts"]) >= 25:
        return state
    # Check if negation already exists
    has_neg = any(
        r["source"] == concept_id and r["edge_type"] == "contradicts" for r in state["relations"]
    )
    if not has_neg and concept_id in contradiction_map:
        target_id = contradiction_map[concept_id]
        if target_id not in state["concepts"]:
            state["concepts"][target_id] = {
                "id": target_id,
                "label": "~" + c["label"],
                "node_type": "concept",
                "vector": c["vector"].copy(),
                "negated": True,
            }
            state["relations"].append(
                {
                    "source": concept_id,
                    "target": target_id,
                    "edge_type": "contradicts",
                    "weight": 1.0,
                }
            )
    return state


def contradiction(state: SemanticState, source_id: str, target_id: str) -> float:
    """Φ: Measure rule-level contradiction (vector distance is heuristic only)."""
    if source_id not in state["concepts"] or target_id not in state["concepts"]:
        return 0.0
    # Check for explicit contradicts edge
    has_edge = any(
        r["source"] == source_id and r["target"] == target_id and r["edge_type"] == "contradicts"
        for r in state["relations"]
    )
    if has_edge:
        return l2_distance(
            state["concepts"][source_id]["vector"], state["concepts"][target_id]["vector"]
        )
    return 0.0


def composition(
    state: SemanticState,
    source_id: str,
    target_id: str,
    compatibility_threshold: float = 0.25,
) -> SemanticState:
    """⊙: Merge compatible concepts by rule."""
    if source_id not in state["concepts"] or target_id not in state["concepts"]:
        return state
    a = state["concepts"][source_id]
    b = state["concepts"][target_id]
    if a["node_type"] != b["node_type"] or a["negated"] != b["negated"]:
        return state
    if l2_distance(a["vector"], b["vector"]) > compatibility_threshold:
        return state
    # Stability-weighted merge
    w_a = (a["vector"][3] + 0.01) / (a["vector"][3] + b["vector"][3] + 0.02)
    w_b = 1 - w_a
    merged_vec = w_a * a["vector"] + w_b * b["vector"]
    merged: Concept = {
        "id": source_id,
        "label": a["label"] if len(a["label"]) <= len(b["label"]) else b["label"],
        "node_type": a["node_type"],
        "vector": merged_vec,
        "negated": a["negated"],
    }
    new_concepts = {k: v for k, v in state["concepts"].items() if k != target_id}
    new_concepts[source_id] = merged
    # Redirect edges
    for r in state["relations"]:
        if r["source"] == target_id:
            r["source"] = source_id
        if r["target"] == target_id:
            r["target"] = source_id
    # Remove self-loops and dedup
    seen = set()
    new_relations = []
    for r in state["relations"]:
        if r["source"] == r["target"]:
            continue
        key = f"{r['source']}|{r['target']}|{r['edge_type']}"
        if key not in seen:
            seen.add(key)
            new_relations.append(r)
    return {
        "concepts": new_concepts,
        "relations": new_relations,
        "entropy": state["entropy"],
        "curvature": state["curvature"],
        "stability": state["stability"],
        "step": state["step"],
    }


def representation(
    state: SemanticState,
    projection_transform: MatrixN,
    reconstruction_transform: MatrixN,
    blend: float = 0.8,
) -> SemanticState:
    """Ψ: Lossy round-trip projection with distortion guard."""
    eps_proj = 0.20
    concepts = dict(state["concepts"])
    for cid, c in concepts.items():
        v = c["vector"]
        p = projection_transform @ v
        reconstructed = reconstruction_transform @ p
        blended = (1 - blend) * v + blend * reconstructed
        candidate = blended
        if l2_distance(v, candidate) < eps_proj:
            concepts[cid] = {**c, "vector": candidate}
    return {**state, "concepts": concepts}


def normalization(state: SemanticState, similarity_threshold: float = 0.98) -> SemanticState:
    """Λ: Deduplicate near-identical concepts."""
    concepts = dict(state["concepts"])
    ids = list(concepts.keys())
    removed = set()
    for i, id_a in enumerate(ids):
        if id_a in removed:
            continue
        for id_b in ids[i + 1 :]:
            if id_b in removed:
                continue
            a = concepts[id_a]
            b = concepts[id_b]
            if a["negated"] == b["negated"]:
                sim = 1 - cosine_distance(a["vector"], b["vector"])
                if sim > similarity_threshold:
                    # Merge into average
                    avg_vec = (a["vector"] + b["vector"]) / 2
                    concepts[id_a] = {**a, "vector": avg_vec}
                    removed.add(id_b)
    for rid in removed:
        del concepts[rid]
    # Clean relations
    relations = [
        r for r in state["relations"] if r["source"] not in removed and r["target"] not in removed
    ]
    return {
        "concepts": concepts,
        "relations": relations,
        "entropy": state["entropy"],
        "curvature": state["curvature"],
        "stability": state["stability"],
        "step": state["step"],
    }


def stabilization(
    state: SemanticState,
    previous_state: SemanticState | None,
    epsilon: float = 1e-3,
) -> tuple[SemanticState, bool]:
    """Ω: Detect convergence via aggregate metrics."""
    if previous_state is None:
        return state, False
    # Compare entropy, curvature, stability deltas
    delta_entropy = abs(state["entropy"] - previous_state["entropy"])
    delta_curvature = abs(state["curvature"] - previous_state["curvature"])
    delta_stability = abs(state["stability"] - previous_state["stability"])
    converged = delta_entropy < epsilon and delta_curvature < epsilon and delta_stability < epsilon
    return state, converged


# ----------------------------------------------------------------------
# 6. Full OFTM flow
# ----------------------------------------------------------------------
def oftm_flow(
    state: SemanticState,
    transform_w: MatrixN,
    b: VectorN,
    contradiction_map: dict[str, str],
    projection_transform: MatrixN,
    reconstruction_transform: MatrixN,
    previous_state: SemanticState | None = None,
) -> tuple[SemanticState, bool]:
    """Execute full OFTM pipeline: Δ Ξ ¬ Φ ⊙ Ψ Λ Ω."""
    state = distinction(state)
    state = recursion(state, transform_w, b)
    # Apply semantic negation / counterfactual to all concepts
    for cid in list(state["concepts"].keys()):
        state = counterfactual(state, cid, contradiction_map)
    # Compute contradiction scores on all edges
    for r in state["relations"]:
        if r["edge_type"] == "contradicts":
            r["weight"] = contradiction(state, r["source"], r["target"])
    state = representation(state, projection_transform, reconstruction_transform)
    state = normalization(state)
    return stabilization(state, previous_state)


# ----------------------------------------------------------------------
# 7. Particle bridge
# ----------------------------------------------------------------------
def classify_particle(vector: Vector4, particle_db: list[Particle]) -> Particle:
    """Nearest attractor label only – classification is approximate."""
    best = None
    best_dist = float("inf")
    for p in particle_db:
        d = l2_distance(vector, p["vector"])
        if d < best_dist:
            best_dist = d
            best = p
    return best


def discretize_state(state: SemanticState, particle_db: list[Particle]) -> dict[str, str]:
    """Map each concept id to its nearest particle label."""
    mapping: dict[str, str] = {}
    for cid, c in state["concepts"].items():
        p = classify_particle(c["vector"], particle_db)
        mapping[cid] = p["id"]
    return mapping


def embed_particles(mapping: dict[str, str], particle_db: list[Particle]) -> SemanticState:
    """Create a SemanticState from particle labels."""
    concepts: dict[str, Concept] = {}
    for cid, pid in mapping.items():
        p = next((pt for pt in particle_db if pt["id"] == pid), None)
        if p:
            concepts[cid] = {
                "id": cid,
                "label": p["symbol"],
                "node_type": "concept",
                "vector": p["vector"].copy(),
                "negated": False,
            }
    return {
        "concepts": concepts,
        "relations": [],
        "entropy": 0.0,
        "curvature": 0.0,
        "stability": 1.0,
        "step": 0,
    }


# ----------------------------------------------------------------------
# 8. Particle reaction algebra
# ----------------------------------------------------------------------
def particle_react(a: Particle, b: Particle, particle_db: list[Particle]) -> Particle:
    """⊕: Forced reaction – geometric merge then reclassify."""
    merged_vec = (a["vector"] + b["vector"]) / 2
    return classify_particle(merged_vec, particle_db)


def particle_compose(a: Particle, b: Particle) -> Particle:
    """⊙: Passive composition – stability-weighted projection."""
    w_a = (a["stability"] + 0.01) / (a["stability"] + b["stability"] + 0.02)
    w_b = 1 - w_a
    merged_vec = w_a * a["vector"] + w_b * b["vector"]
    # Return a synthetic particle (not reclassified)
    return {
        "id": f"{a['id']}_{b['id']}",
        "symbol": f"{a['symbol']}⊙{b['symbol']}",
        "category": a["category"],
        "vector": merged_vec,
        "torsion": (a["torsion"] + b["torsion"]) / 2,
        "alignment": (a["alignment"] + b["alignment"]) / 2,
        "entropy": (a["entropy"] + b["entropy"]) / 2,
        "stability": (a["stability"] + b["stability"]) / 2,
    }


# ----------------------------------------------------------------------
# 9. Engine-level API
# ----------------------------------------------------------------------
class QRFTComputationalEngine:
    """Symbolic / logical / adjoint core."""

    def __init__(self, particle_db: list[Particle]) -> None:
        self.particle_db = particle_db
        self.W = np.eye(4) * 0.99  # Default near-identity transform
        self.b = np.zeros(4)
        self.projection_W = np.array([[1, 0, 0, 0], [0, 1, 0, 0]])
        self.reconstruction_W = np.array([[1, 0], [0, 1], [0, 0], [0, 0]])
        self.contradiction_map: dict[str, str] = {}

    def step(self, state: SemanticState) -> SemanticState:
        """One logical/adjoint step."""
        return oftm_flow(
            state,
            self.W,
            self.b,
            self.contradiction_map,
            self.projection_W,
            self.reconstruction_W,
        )[0]

    def run(self, state: SemanticState, max_iters: int = 50) -> SemanticState:
        """Iterate step() up to max_iters or convergence."""
        prev: SemanticState | None = None
        for _ in range(max_iters):
            state, converged = oftm_flow(
                state,
                self.W,
                self.b,
                self.contradiction_map,
                self.projection_W,
                self.reconstruction_W,
                prev,
            )
            if converged:
                break
            prev = state
        return state
