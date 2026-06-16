"""
reasoning package — Symbolic reasoning engine inspired by K-PeTTA MeTTa/Prolog.
Extracted patterns: Space (atom store), Term algebra, PatternMatcher, PLN inference, Vector spaces.
"""

from .pln import Belief, InferenceRule, PLNFrontend, TruthValue
from .space import Atom, MatchResult, Pattern, Space, Term
from .vector import VectorSpace, VectorStore

__all__ = [
    "Space",
    "Atom",
    "Term",
    "Pattern",
    "MatchResult",
    "PLNFrontend",
    "TruthValue",
    "InferenceRule",
    "Belief",
    "VectorSpace",
    "VectorStore",
]
