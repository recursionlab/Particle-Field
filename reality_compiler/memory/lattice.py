"""
Memory Lattice - LRU-bounded persistence substrate with 4 Anchors of Meaning.

The 4 Anchors serve as the foundational coordinates of the Mnēmaic Site:
1. Tag - Fuzzy Semantic Tag (local morphism for consistency)
2. Track - Weight of Meaning / What/Why (local morphism for consistency)
3. Relate - Relational Weight / Global Gravity (Geometric Soldering Form)
4. Locate - GPS Index Coordinate (Geometric Soldering Form)

Tag and Track function as local morphisms for consistency.
Relate and Locate serve as Geometric Soldering Forms that identify the tangent
spaces of emergent results with the underlying model geometry.
"""

import uuid
from typing import Any

import numpy as np

from reality_compiler.operator_meta import OperatorMeta


class MemoryLattice:
    """
    Implements the 4 Anchors of Memory with LRU eviction and torsion storage.

    The 4 Anchors:
    - Tag: Fuzzy semantic tag (local morphism)
    - Track: Weight of meaning / What/Why (local morphism)
    - Relate: Relational Weight / Global Gravity (Geometric Soldering Form)
    - Locate: GPS Index Coordinate (Geometric Soldering Form)

    Additionally stores residual torsion from RecursiveCollapse events
    as Associator Failure signatures for Adelic Gluing.
    """

    _meta = OperatorMeta(
        name="MemoryLattice",
        display_name="Memory Lattice",
        domain="dict[str, Any]",
        codomain="MemoryLattice",
        description="LRU-bounded persistence substrate with 4 Anchors of Meaning (Tag, Track, Relate, Locate)",
        category="memory",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["memory_lattice", "memory"],
        tags=["memory", "lattice", "lru", "anchors", "anchors_of_meaning"],
        examples=["lattice = MemoryLattice()", "lattice.anchor('tag', 'why', 1.0, 'coord')"],
        mathematical_definition=None,
        stability_notes="LRU eviction with torsion storage; bounded by max_memory"
    )

    def __init__(self, max_anchors: int = 1000):
        self._max_memory = max_anchors
        self._memory_lattice: dict[str, dict[str, Any]] = {}
        self._memory_order: list[str] = []  # For LRU tracking

    def anchor(
        self,
        label: str,
        why: str,
        weight: float,
        coordinate: str,
        alliance: float = 0.0,
        torsion_residue: np.ndarray | None = None,
    ) -> str:
        """
        Create a new memory anchor with the 4 Anchors of Meaning.

        Args:
            label: Fuzzy semantic tag (Tag - local morphism)
            why: Weight of meaning / What/Why (Track - local morphism)
            weight: Relational weight / Global gravity (Relate - Soldering Form)
            coordinate: GPS index coordinate (Locate - Soldering Form)
            alliance: Relational Rank (Social Intelligence metric)
            torsion_residue: Residual torsion from Associator Failure [A,B,C] ≠ 0

        Returns:
            Anchor ID
        """
        anchor_id = str(uuid.uuid4())[:8]
        anchor_data = {
            "1_Tag": label,
            "2_Track": why,
            "3_Relate": weight,
            "4_Locate": coordinate,
            "5_Alliance": alliance,
        }

        # Store torsion residue for Adelic Gluing (harvested from collapses)
        if torsion_residue is not None:
            anchor_data["6_TorsionResidue"] = torsion_residue.tolist()

        # LRU eviction if at capacity
        if len(self._memory_lattice) >= self._max_memory:
            oldest = self._memory_order.pop(0)
            del self._memory_lattice[oldest]
            logger.debug("Memory lattice LRU eviction", extra={"evicted_anchor": oldest})

        self._memory_lattice[anchor_id] = anchor_data
        self._memory_order.append(anchor_id)

        return anchor_id

    def forget_low_resonance(self, threshold: float = 0.2) -> None:
        """Active entropy sink - prunes anchors with relational weight (Relate) below threshold.

        This is the Crystallization Forgetting stage - prevents GhostTrace bloat
        by prioritizing structural salience of anchors over raw historical data.
        """
        to_remove = [
            aid for aid, data in self._memory_lattice.items() if data["3_Relate"] < threshold
        ]
        for aid in to_remove:
            del self._memory_lattice[aid]
            if aid in self._memory_order:
                self._memory_order.remove(aid)
        if to_remove:
            logger.info(
                f"MemoryLattice: Crystallization Forgetting - Pruned {len(to_remove)} low-resonance anchors."
            )

    def get(self, anchor_id: str) -> dict[str, Any] | None:
        """Get anchor by ID."""
        return self._memory_lattice.get(anchor_id)

    def get_all(self) -> dict[str, dict[str, Any]]:
        """Get read-only copy of all anchors."""
        return dict(self._memory_lattice)

    def __len__(self) -> int:
        return len(self._memory_lattice)

    def __contains__(self, anchor_id: str) -> bool:
        return anchor_id in self._memory_lattice

    def get_latest_anchor_id(self) -> str | None:
        """Get the most recent anchor ID."""
        return self._memory_order[-1] if self._memory_order else None

    def get_anchor(self, anchor_id: str) -> dict[str, Any] | None:
        """Get anchor data by ID."""
        return self._memory_lattice.get(anchor_id)

    @property
    def anchors(self) -> dict[str, dict[str, Any]]:
        """Read-only access to all anchors."""
        return dict(self._memory_lattice)


# Register all operators with _meta attribute
from reality_compiler.operator_meta import register_operator

register_operator(MemoryLattice._meta)
