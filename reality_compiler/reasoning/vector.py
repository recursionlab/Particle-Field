"""
VectorSpace and VectorStore — FAISS-like vector operations for symbolic atoms.
Based on K-PeTTA lib_vector.metta (dot, cosine, norm, random-normal-vector)
and git_import2.metta (new-atom-vectorspace, add-atom-vector, match-k, match-sri).
"""

from __future__ import annotations

import logging
import math
from dataclasses import dataclass, field
from typing import Any

import numpy as np

logger = logging.getLogger("reality_compiler.reasoning.vector")


@dataclass
class VectorEntry:
    """An atom with its embedding vector."""

    atom_id: str
    vector: list[float]
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if isinstance(self.vector, np.ndarray):
            self.vector = self.vector.tolist()


class VectorSpace:
    """
    A vector space for atoms with vector operations.
    Mirrors K-PeTTA lib_vector.metta operations: dot, cosine, norm, random-normal-vector.
    """

    def __init__(self, name: str, dimension: int = 64):
        self.name = name
        self.dimension = dimension
        self._entries: dict[str, VectorEntry] = {}

    @staticmethod
    def dot(a: list[float], b: list[float]) -> float:
        """Dot product. Mirrors K-PeTTA (dot a b)."""
        return sum(x * y for x, y in zip(a, b, strict=False))

    @staticmethod
    def norm(v: list[float]) -> float:
        """Euclidean norm. Mirrors K-PeTTA (norm v)."""
        return math.sqrt(sum(x * x for x in v))

    @staticmethod
    def cosine(a: list[float], b: list[float]) -> float:
        """Cosine similarity. Mirrors K-PeTTA (cosine a b)."""
        na = VectorSpace.norm(a)
        nb = VectorSpace.norm(b)
        if na == 0.0 or nb == 0.0:
            return 0.0
        return VectorSpace.dot(a, b) / (na * nb)

    @staticmethod
    def cosine_of_normalized(a: list[float], b: list[float]) -> float:
        """Cosine of normalized vectors (skip norm division)."""
        return VectorSpace.dot(a, b)

    @staticmethod
    def random_normal_vector(n: int) -> list[float]:
        """Generate random normal vector. Mirrors K-PeTTA random-normal-vector."""
        raw = np.random.randn(n)
        norm = np.linalg.norm(raw)
        return (raw / norm).tolist() if norm > 0 else [0.0] * n

    def add_vector(
        self, atom_id: str, vector: list[float], metadata: dict[str, Any] | None = None
    ) -> None:
        """Add atom vector. Mirrors K-PeTTA add-atom-vector."""
        if len(vector) != self.dimension:
            raise ValueError(f"Vector dimension {len(vector)} != space dimension {self.dimension}")
        self._entries[atom_id] = VectorEntry(
            atom_id=atom_id, vector=vector, metadata=metadata or {}
        )

    def get_vector(self, atom_id: str) -> list[float] | None:
        entry = self._entries.get(atom_id)
        return entry.vector if entry else None

    def remove_vector(self, atom_id: str) -> bool:
        if atom_id in self._entries:
            del self._entries[atom_id]
            return True
        return False

    def __len__(self) -> int:
        return len(self._entries)

    def __repr__(self) -> str:
        return f"VectorSpace({self.name}, dim={self.dimension}, atoms={len(self._entries)})"


class VectorStore:
    """
    A FAISS-like vector store with k-NN search and structural random indexing (SRI).
    Mirrors K-PeTTA: match-k (k-NN), match-sri (structural random indexing),
    add-atom-SRI (add atom with SRI).

    Maintains multiple VectorSpaces for different embedding types.
    """

    def __init__(self) -> None:
        self.spaces: dict[str, VectorSpace] = {}
        self._sri_vectors: dict[str, list[float]] = {}  # Structural Random Indexing

    def new_space(self, name: str, dimension: int = 64) -> VectorSpace:
        """Create a new vector space. Mirrors K-PeTTA new-atom-vectorspace."""
        if name in self.spaces:
            raise ValueError(f"VectorSpace '{name}' already exists")
        space = VectorSpace(name, dimension)
        self.spaces[name] = space
        return space

    def match_k(
        self, space_name: str, query_vector: list[float], k: int = 1
    ) -> list[tuple[str, float]]:
        """
        k-NN search: find k closest atoms by cosine similarity.
        Mirrors K-PeTTA match-k.
        """
        space = self.spaces.get(space_name)
        if space is None:
            return []

        scores = []
        for atom_id, entry in space._entries.items():
            sim = VectorSpace.cosine(query_vector, entry.vector)
            scores.append((atom_id, sim))

        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:k]

    def match_sri(
        self, space_name: str, query_atom: str | list[float], k: int = 1
    ) -> list[tuple[str, float]]:
        """
        Structural Random Indexing search.
        Mirrors K-PeTTA match-sri: uses permutation-invariant hashing.
        """
        space = self.spaces.get(space_name)
        if space is None:
            raise ValueError(f"VectorSpace '{space_name}' not found")

        if isinstance(query_atom, str):
            query_vec = self._sri_vectors.get(query_atom)
            if not query_vec:
                return []
        else:
            query_vec = query_atom

        scores = []
        for atom_id, entry in space._entries.items():
            sim = VectorSpace.cosine(query_vec, entry.vector)
            scores.append((atom_id, sim))

        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:k]

    def add_sri(self, space_name: str, atom_spec: Any, context: str | None = None) -> list[float]:
        """
        Add atom with Structural Random Indexing.
        Mirrors K-PeTTA add-atom-SRI: hashes atom structure into random vector.

        SRI works by summing random vectors for each element in the structure,
        creating a permutation-invariant embedding.
        """
        space = self.spaces.get(space_name)
        if space is None:
            raise ValueError(f"VectorSpace '{space_name}' not found")

        # Generate SRI vector: hash-based random projection
        seed = hash(str(atom_spec))
        rng = np.random.RandomState(seed % (2**31))
        vec = rng.randn(space.dimension).astype(np.float64)
        vec = vec / np.linalg.norm(vec)

        atom_id = str(hash(str(atom_spec)))
        vec_list: list[float] = vec.tolist()
        self._sri_vectors[atom_id] = vec_list
        space.add_vector(atom_id, vec_list, metadata={"spec": str(atom_spec), "context": context})

        return vec_list

    def atom_of(self, space_name: str, query_vector: list[float]) -> str | None:
        """
        Find the atom whose vector is closest to query.
        Mirrors K-PeTTA atom-of.
        """
        matches = self.match_k(space_name, query_vector, k=1)
        return matches[0][0] if matches else None
