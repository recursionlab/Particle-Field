#!/usr/bin/env python3
"""
QRFT Phase Field Implementation – Preserves contradiction dynamics
Models concepts as oscillating phase states instead of collapsing them.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import (
    Literal,
    TypedDict,
)

# Ensure package discovery from research/
sys.path.append(str(Path(__file__).resolve().parent.parent))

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
# 2. Core data structures - Phase-aware
# ----------------------------------------------------------------------
class Concept(TypedDict):
    id: str
    label: str
    node_type: NodeType
    vector: Vector4
    negated: bool
    phase: float  # Phase angle in radians (0 to 2π)


class PhaseRelation(TypedDict):
    source: str
    target: str
    edge_type: EdgeType
    tension: float  # Contradiction pressure (0 to 1)
    phase_offset: float  # Phase difference between concepts
    frequency: float  # Oscillation frequency


class PhaseState(TypedDict):
    concepts: dict[str, Concept]
    relations: list[PhaseRelation]
    entropy: float
    curvature: float
    stability: float
    step: int
    phase_field_energy: dict[
        str, float
    ]  # Now contains absolute_activity, net_cancellation, distribution, is_quiescent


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
# 5. Phase Field Operators
# ----------------------------------------------------------------------
def initialize_phase_state(state: PhaseState) -> PhaseState:
    """Initialize all concepts with random phase angles."""
    concepts = dict(state["concepts"])
    for _cid, c in concepts.items():
        c["phase"] = float(np.random.rand() * 2 * np.pi)
    return {**state, "concepts": concepts}


def compute_phase_tension(c1: Concept, c2: Concept) -> float:
    """Compute tension from phase difference and vector distance."""
    phase_diff = abs(c1["phase"] - c2["phase"])
    # Normalize phase difference to 0-1
    phase_tension = min(phase_diff / np.pi, 1.0 - phase_diff / np.pi)
    vector_tension = l2_distance(c1["vector"], c2["vector"])
    return (phase_tension + vector_tension) / 2


def phase_oscillate(state: PhaseState, dt: float = 0.1) -> PhaseState:
    """Advance all concept phases by dt, creating oscillation dynamics."""
    concepts = dict(state["concepts"])
    for _cid, c in concepts.items():
        # Each concept oscillates at frequency proportional to its entropy
        freq = 0.5 + c["vector"][2] * 2  # entropy is at index 2
        c["phase"] = (c["phase"] + freq * dt) % (2 * np.pi)
    return {**state, "concepts": concepts}


def update_phase_relations(state: PhaseState) -> PhaseState:
    """Update all relations with current phase offsets and tensions."""
    relations = []
    for r in state["relations"]:
        src = state["concepts"].get(r["source"])
        tgt = state["concepts"].get(r["target"])
        if src and tgt:
            phase_offset = (src["phase"] - tgt["phase"]) % (2 * np.pi)
            tension = compute_phase_tension(src, tgt)
            relations.append(
                {
                    **r,
                    "phase_offset": phase_offset,
                    "tension": tension,
                    "frequency": 0.5 + tension,  # Higher tension = faster oscillation
                }
            )
    return {**state, "relations": relations}


def compute_phase_field_energy(state: PhaseState) -> dict[str, float]:
    """Compute both absolute activity and net cancellation in the phase field."""
    absolute_energy = 0.0  # Total magnitude of all tensions
    net_energy = 0.0  # Signed sum (can cancel)
    tension_distribution = []  # Individual tensions for distribution analysis

    for r in state["relations"]:
        if r["edge_type"] == "contradicts":
            tension = r["tension"]
            phase_offset = r.get("phase_offset", 0)
            # Signed contribution (can cancel)
            signed = tension * np.sin(phase_offset)
            absolute_energy += abs(signed)
            net_energy += signed
            tension_distribution.append(
                {
                    "source": r["source"],
                    "target": r["target"],
                    "magnitude": tension,
                    "signed": signed,
                    "phase_offset": phase_offset,
                }
            )

    return {
        "absolute_activity": absolute_energy,
        "net_cancellation": net_energy,
        "distribution": tension_distribution,
        "is_quiescent": abs(net_energy) < 1e-6 and absolute_energy > 0.1,
    }


def phase_stabilization(
    state: PhaseState, previous_state: PhaseState | None, epsilon: float = 1e-3
) -> tuple[PhaseState, bool]:
    """Detect phase-lock (resonance) instead of collapse."""
    if previous_state is None:
        return state, False

    # Check if phases are converging (locking)
    phase_drift = 0.0
    for cid, c in state["concepts"].items():
        prev_c = previous_state["concepts"].get(cid)
        if prev_c:
            phase_drift += abs(c["phase"] - prev_c["phase"])

    # Normalize drift
    avg_drift = phase_drift / max(len(state["concepts"]), 1)

    # Phase-lock occurs when drift is minimal
    phase_locked = avg_drift < epsilon

    return state, phase_locked


def oftm_phase_flow(
    state: PhaseState,
    transform_w: MatrixN,
    b: VectorN,
    previous_state: PhaseState | None = None,
) -> tuple[PhaseState, bool]:
    """Execute phase-aware OFTM pipeline: oscillate → update relations → detect phase-lock."""
    state = phase_oscillate(state)
    state = update_phase_relations(state)
    state["phase_field_energy"] = compute_phase_field_energy(state)
    return phase_stabilization(state, previous_state)


# ----------------------------------------------------------------------
# 6. Phase-aware Engine
# ----------------------------------------------------------------------
class QRFTPhaseFieldEngine:
    """Phase field engine that preserves contradiction dynamics."""

    def __init__(self, particle_db: list[Particle]) -> None:
        self.particle_db = particle_db
        self.W = np.eye(4) * 0.99
        self.b = np.zeros(4)

    def step(self, state: PhaseState) -> PhaseState:
        """One phase evolution step."""
        return oftm_phase_flow(state, self.W, self.b)[0]

    def run(self, state: PhaseState, max_iters: int = 50) -> PhaseState:
        """Iterate step() up to max_iters or phase-lock."""
        prev: PhaseState | None = None
        for _ in range(max_iters):
            state, phase_locked = oftm_phase_flow(state, self.W, self.b, prev)
            if phase_locked:
                break
            prev = state
        return state


# ----------------------------------------------------------------------
# 7. Utility functions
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


def discretize_state(state: PhaseState, particle_db: list[Particle]) -> dict[str, str]:
    """Map each concept id to its nearest particle label."""
    mapping: dict[str, str] = {}
    for cid, c in state["concepts"].items():
        p = classify_particle(c["vector"], particle_db)
        mapping[cid] = p["id"]
    return mapping
