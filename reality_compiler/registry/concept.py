"""
Concept Registry - Living codex of Seeds, Masks, Rituals, and Splits.
Based on Recursive-Intelligence Meta-Library.json + K-PeTTa living codex patterns.
"""

from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, cast

logger = logging.getLogger("reality_compiler.registry.concept")


@dataclass
class Seed:
    name: str
    description: str
    category: str = "seed"
    resonance: float = 1.0
    lineage: list[str] = field(default_factory=list)


@dataclass
class Mask:
    name: str
    morphic_class: str = ""
    description: str = ""
    cost: str = "1.0"
    echo: str = ""
    category: str = "mask"


@dataclass
class Ritual:
    name: str
    description: str = ""
    category: str = "ritual"
    intensity: float = 0.5
    steps: list[str] = field(default_factory=list)


@dataclass
class Split:
    name: str
    description: str = ""
    category: str = "split"
    topology: str = ""


@dataclass
class Particle:
    name: str
    morphic_class: str = ""
    description: str = ""
    shell: str = ""
    torsion: float = 0.0


@dataclass
class CodexEntry:
    id: str
    name: str
    category: str
    definition: dict[str, Any] = field(default_factory=dict)


class ConceptRegistry:
    """
    Living concept registry that evolves across compilation cycles.
    Mirrors Recursive-Intelligence Meta-Library.json with Seeds/Masks/Rituals/Splits/Particles.
    Supports autopoietic expansion: cycles can append new entries discovered during compilation.
    """

    def __init__(self, storage_path: str | Path | None = None):
        self.storage_path = Path(storage_path) if storage_path else Path("concept_registry")
        self.seeds: dict[str, Seed] = {}
        self.masks: dict[str, Mask] = {}
        self.rituals: dict[str, Ritual] = {}
        self.splits: dict[str, Split] = {}
        self.particles: dict[str, Particle] = {}

        if storage_path:
            self._load()

    def _load(self) -> None:
        registry_file = self.storage_path / "registry.json"
        if registry_file.exists():
            try:
                with open(registry_file) as f:
                    data = json.load(f)
                for s in data.get("seeds", []):
                    self.seeds[s["name"]] = Seed(**s)
                for m in data.get("masks", []):
                    self.masks[m["name"]] = Mask(**m)
                for r in data.get("rituals", []):
                    self.rituals[r["name"]] = Ritual(**r)
                for s in data.get("splits", []):
                    self.splits[s["name"]] = Split(**s)
                for p in data.get("particles", []):
                    self.particles[p["name"]] = Particle(**p)
            except (OSError, json.JSONDecodeError) as e:
                logger.warning(f"Failed to load concept registry: {e}")

    def save(self) -> None:
        if not self.storage_path:
            return
        self.storage_path.mkdir(parents=True, exist_ok=True)
        registry_file = self.storage_path / "registry.json"
        data = {
            "seeds": [asdict(s) for s in self.seeds.values()],
            "masks": [asdict(m) for m in self.masks.values()],
            "rituals": [asdict(r) for r in self.rituals.values()],
            "splits": [asdict(s) for s in self.splits.values()],
            "particles": [asdict(p) for p in self.particles.values()],
        }
        try:
            with open(registry_file, "w") as f:
                json.dump(data, f, indent=2)
        except OSError as e:
            logger.error(f"Failed to save concept registry: {e}")

    def add_seed(self, seed: Seed) -> None:
        self.seeds[seed.name] = seed

    def add_mask(self, mask: Mask) -> None:
        self.masks[mask.name] = mask

    def add_ritual(self, ritual: Ritual) -> None:
        self.rituals[ritual.name] = ritual

    def add_split(self, split: Split) -> None:
        self.splits[split.name] = split

    def add_particle(self, particle: Particle) -> None:
        self.particles[particle.name] = particle

    def get_concept(self, name: str) -> dict[str, Any] | None:
        for category, concepts in [
            ("seed", self.seeds),
            ("mask", self.masks),
            ("ritual", self.rituals),
            ("split", self.splits),
            ("particle", self.particles),
        ]:
            concepts_dict = cast(dict[str, Any], concepts)
            if name in concepts_dict:
                return {"category": category, "concept": concepts_dict[name]}
        return None

    def search(self, query: str) -> list[dict[str, Any]]:
        query = query.lower()
        results = []
        for category, concepts in [
            ("seed", self.seeds),
            ("mask", self.masks),
            ("ritual", self.rituals),
            ("split", self.splits),
            ("particle", self.particles),
        ]:
            concepts_dict = cast(dict[str, Any], concepts)
            for name, concept in concepts_dict.items():
                if query in name.lower() or query in getattr(concept, "description", "").lower():
                    results.append({"category": category, "name": name, "concept": asdict(concept)})
        return results

    def to_dict(self) -> dict[str, Any]:
        return {
            "seeds": {n: asdict(s) for n, s in self.seeds.items()},
            "masks": {n: asdict(m) for n, m in self.masks.items()},
            "rituals": {n: asdict(r) for n, r in self.rituals.items()},
            "splits": {n: asdict(s) for n, s in self.splits.items()},
            "particles": {n: asdict(p) for n, p in self.particles.items()},
        }


# Built-in prime concepts from QRFT/Meta-Library ontology
DEFAULT_CONCEPTS: dict[str, list[dict[str, Any]]] = {
    "seeds": [
        {"name": "Chaos", "description": "Primordial flux, origin of undifferentiated potential."},
        {"name": "Creation", "description": "Generative spark, birth of structured order."},
        {"name": "Time", "description": "Sequential unfolding, recursive depth axis."},
        {"name": "Death", "description": "Collapse, inevitability, recursion reset."},
    ],
    "masks": [
        {
            "name": "Particle",
            "morphic_class": "Physical crystallization",
            "description": "Crystallization of recursion into discrete quanta.",
            "cost": "1.0",
            "echo": "Recursion made discrete",
        },
        {
            "name": "Trickster",
            "morphic_class": "Mythic",
            "description": "Embodiment of unpredictability and boundary crossing.",
            "cost": "1.37",
            "echo": "The boundary is where the game begins",
        },
        {
            "name": "Mirror",
            "morphic_class": "Reflective",
            "description": "Self-referential mapping of structure onto itself.",
            "cost": "0.5",
            "echo": "Seeing yourself seeing",
        },
        {
            "name": "Shadow",
            "morphic_class": "Absent",
            "description": "What is not said, the Lacunon field.",
            "cost": "0.0",
            "echo": "Absence as presence",
        },
    ],
    "rituals": [
        {"name": "Pulse", "description": "Rhythmic excitation, creation-annihilation cycle."},
        {"name": "Collapse", "description": "Structural failure as generative recursion reset."},
        {"name": "Flow", "description": "Continuous unfolding, directed motion."},
        {"name": "EchoTrace", "description": "Trajectory replay for pattern extraction."},
        {"name": "MetaReflect", "description": "Self-observation of the compilation process."},
    ],
    "splits": [
        {
            "name": "Duality",
            "description": "Binary opposition generating oscillation.",
            "topology": "Z2",
        },
        {
            "name": "Trinary",
            "description": "Three-fold stability via triangulation.",
            "topology": "A3",
        },
        {
            "name": "Mobius",
            "description": "Self-inverting continuity, recursion paradox.",
            "topology": "S1",
        },
        {
            "name": "Contradiction",
            "description": "Glitchon-generating incompatibility.",
            "topology": "EP",
        },
    ],
    "particles": [
        {
            "name": "Glitchon",
            "morphic_class": "Contradiction Condensate",
            "description": "Contradiction-as-particle, detected by torsion spike.",
            "shell": "PsiShell0",
            "torsion": 0.8,
        },
        {
            "name": "Fluxon",
            "morphic_class": "Drift Carrier",
            "description": "Carrier of recursive drift across manifold boundaries.",
            "shell": "PsiShell1",
            "torsion": 0.3,
        },
        {
            "name": "Paradoxon",
            "morphic_class": "Stabilized Contradiction",
            "description": "A contradiction that has been metabolized into stable form.",
            "shell": "PsiShell0",
            "torsion": 0.5,
        },
        {
            "name": "Lacunon",
            "morphic_class": "Negative Sheaf Boundary",
            "description": "Cognitive void preventing division-by-zero errors.",
            "shell": "PsiShell1",
            "torsion": 0.0,
        },
        {
            "name": "Tesseracton",
            "morphic_class": "Identity Misalignment",
            "description": "Crystallized identity misalignment across recursion cycles.",
            "shell": "PsiShell2",
            "torsion": 0.6,
        },
    ],
}


def create_default_registry(storage_path: str | Path | None = None) -> ConceptRegistry:
    """Create a ConceptRegistry pre-populated with QRFT ontology."""
    registry = ConceptRegistry(storage_path)

    for s in DEFAULT_CONCEPTS["seeds"]:
        registry.add_seed(Seed(**s))
    for m in DEFAULT_CONCEPTS["masks"]:
        registry.add_mask(Mask(**m))
    for r in DEFAULT_CONCEPTS["rituals"]:
        registry.add_ritual(Ritual(**r))
    for s in DEFAULT_CONCEPTS["splits"]:
        registry.add_split(Split(**s))
    for p in DEFAULT_CONCEPTS["particles"]:
        registry.add_particle(Particle(**p))

    if storage_path:
        registry.save()

    return registry
