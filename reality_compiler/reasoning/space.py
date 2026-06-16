"""
Space, Atom, Term, and Pattern — The atomic units of the symbolic reasoning engine.
Based on K-PeTTA metta.pl (Prolog MeTTa engine) + spaces.pl (atom space) patterns.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field

logger = logging.getLogger("reality_compiler.reasoning.space")


@dataclass(frozen=True)
class Atom:
    """An atomic symbol in the reasoning space. Immutable and hashable."""

    value: str
    type_hint: str = "Symbol"

    def __post_init__(self) -> None:
        if not isinstance(self.value, str):
            object.__setattr__(self, "value", str(self.value))

    def to_term(self) -> Term:
        return Term(atom=self)

    def __repr__(self) -> str:
        return self.value


@dataclass
class Term:
    """
    A term in the reasoning language. Can be an Atom or a compound expression.
    Mirrors K-PeTTA MeTTa S-expressions: (head arg1 arg2 ...).
    """

    atom: Atom | None = None
    head: Atom | None = None
    args: list[Term] = field(default_factory=list)

    @classmethod
    def make_atom(cls, value: str) -> Term:
        return cls(atom=Atom(value))

    @classmethod
    def expr(cls, head: str, *args: Term) -> Term:
        return cls(head=Atom(head), args=list(args))

    @classmethod
    def parse_sexpr(cls, s: str) -> Term:
        """Parse a simple S-expression string. Mirrors K-PeTTA parser.pl."""
        s = s.strip()
        if s.startswith("(") and s.endswith(")"):
            inner = s[1:-1].strip()
            parts = cls._split_parts(inner)
            if parts:
                head = cls.make_atom(parts[0])
                args = [cls.parse_sexpr(p) for p in parts[1:]]
                return cls(head=head.atom, args=args)
            return cls()
        return cls.make_atom(s)

    @staticmethod
    def _split_parts(s: str) -> list[str]:
        parts = []
        depth = 0
        current = []
        for ch in s:
            if ch == "(":
                depth += 1
                current.append(ch)
            elif ch == ")":
                depth -= 1
                current.append(ch)
            elif ch.isspace() and depth == 0:
                if current:
                    parts.append("".join(current))
                    current = []
            else:
                current.append(ch)
        if current:
            parts.append("".join(current))
        return parts

    def is_atom(self) -> bool:
        return self.atom is not None

    def is_expr(self) -> bool:
        return self.head is not None

    def __repr__(self) -> str:
        if self.is_atom():
            return repr(self.atom)
        if self.is_expr():
            return f"({self.head} {' '.join(repr(a) for a in self.args)})"
        return "()"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Term):
            return NotImplemented
        return self.atom == other.atom and self.head == other.head and self.args == other.args

    def __hash__(self) -> int:
        return hash((self.atom, self.head, tuple(self.args)))


@dataclass
class Pattern:
    """
    A pattern for matching against terms. Supports variables and wildcards.
    Mirrors K-PeTTA spaces.pl match() with variables.
    """

    template: Term
    variables: dict[str, Atom | None] = field(default_factory=dict)

    @classmethod
    def parse(cls, s: str) -> Pattern:
        term = Term.parse_sexpr(s)
        return cls(template=term)


@dataclass
class MatchResult:
    """Result of matching a pattern against space atoms."""

    matched: bool
    bindings: dict[str, Atom] = field(default_factory=dict)
    matched_term: Term | None = None


class Space:
    """
    An atom space — a container for terms with add/remove/match/get-atoms operations.
    Mirrors K-PeTTA spaces.pl: add-atom, remove-atom, get-atoms, match with pattern.

    Spaces are identified by &-prefixed names like &kb, &self, &mork.
    """

    def __init__(self, name: str = "&self"):
        self.name = name
        self._terms: dict[str, Term] = {}  # keyed by hash
        self._predicate_index: dict[str, list[str]] = {}

    def add(self, term: Term) -> None:
        """Add a term to the space. Mirrors spaces.pl add-atom."""
        key = str(hash(term))
        self._terms[key] = term
        if term.is_expr() and term.head:
            self._predicate_index.setdefault(term.head.value, []).append(key)

    def add_string(self, sexpr: str) -> Term:
        """Parse and add an S-expression string. Mirrors MeTTa 'add-atom'."""
        term = Term.parse_sexpr(sexpr)
        self.add(term)
        return term

    def remove(self, term: Term) -> bool:
        """Remove a term from the space. Mirrors spaces.pl remove-atom."""
        key = str(hash(term))
        if key in self._terms:
            del self._terms[key]
            if term.is_expr() and term.head:
                idx = self._predicate_index.get(term.head.value, [])
                if key in idx:
                    idx.remove(key)
            return True
        return False

    def get_atoms(self) -> list[Term]:
        """Get all atoms in the space. Mirrors spaces.pl get-atoms."""
        return list(self._terms.values())

    def match(self, pattern: Pattern) -> list[MatchResult]:
        """
        Match a pattern against all terms in the space.
        Mirrors spaces.pl match/4 with conjunctive patterns and variables.
        """
        results = []
        for term in self._terms.values():
            bindings: dict[str, Atom | None] = {}
            if self._match_recursive(pattern.template, term, bindings):
                results.append(
                    MatchResult(
                        matched=True,
                        bindings={k: v for k, v in bindings.items() if v is not None},
                        matched_term=term,
                    )
                )
        return results

    def match_string(self, pattern_str: str) -> list[MatchResult]:
        """Parse and match an S-expression pattern string."""
        return self.match(Pattern.parse(pattern_str))

    def _match_recursive(self, pattern: Term, term: Term, bindings: dict[str, Atom | None]) -> bool:
        """Recursive pattern matching with variable binding."""
        # Variable patterns start with $
        if pattern.is_atom() and pattern.atom:
            pval = pattern.atom.value
            if pval.startswith("$"):
                if pval in bindings:
                    return bindings[pval] == (term.atom if term.is_atom() else None)
                bindings[pval] = term.atom if term.is_atom() else None
                return True
            if pval == "_":
                return True  # Wildcard
            return term.is_atom() and term.atom == pattern.atom

        # Expression patterns
        if pattern.is_expr() and term.is_expr():
            if pattern.head != term.head:
                return False
            if len(pattern.args) != len(term.args):
                return False
            return all(
                self._match_recursive(pa, ta, bindings)
                for pa, ta in zip(pattern.args, term.args, strict=False)
            )

        return False

    def query(self, pattern_str: str) -> list[Term]:
        """Query the space and return matched terms. Mirrors MeTTa match()."""
        results = self.match_string(pattern_str)
        return [r.matched_term for r in results if r.matched_term]

    def count(self, pattern_str: str | None = None) -> int:
        """Count atoms matching a pattern. Mirrors match-count in lib_spaces.metta."""
        if pattern_str is None:
            return len(self._terms)
        return len(self.query(pattern_str))

    def __len__(self) -> int:
        return len(self._terms)

    def __repr__(self) -> str:
        return f"Space({self.name}, atoms={len(self._terms)})"
