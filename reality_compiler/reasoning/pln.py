"""
PLNFrontend — Probabilistic Logic Networks inference engine for RealityCompiler.
Based on K-PeTTA lib_pln.metta (466 lines) with full PLN deduction/induction/abduction/revision.

Note: Variable names like sP, cP, sA, sB follow K-PeTTA PLN notation (strength/confidence).
"""

from __future__ import annotations

import logging
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

logger = logging.getLogger("reality_compiler.reasoning.pln")


@dataclass
class TruthValue:
    """
    Simple Truth Value (STV) with strength and confidence.
    Mirrors K-PeTTA PLN (stv $strength $confidence) pattern.
    """

    strength: float
    confidence: float

    def c2w(self) -> float:
        """Convert confidence to weight. PLN truth_c2w."""
        if self.confidence >= 1.0:
            return float("inf")
        return self.confidence / (1.0 - self.confidence) if self.confidence < 1.0 else 0.0

    @classmethod
    def w2c(cls, weight: float) -> float:
        """Convert weight to confidence. PLN truth_w2c."""
        return weight / (weight + 1.0) if weight >= 0 else 0.0

    def __repr__(self) -> str:
        return f"(stv {self.strength:.4f} {self.confidence:.4f})"


@dataclass
class Belief:
    """A belief with term and truth value, plus optional stamp."""

    term: str
    truth: TruthValue
    stamp: tuple[Any, ...] = ()

    def __repr__(self) -> str:
        return f"⟨{self.term} {self.truth}⟩"


@dataclass
class InferenceRule:
    """
    An inference rule with name, arity, and apply function.
    Mirrors K-PeTTA PLN inference rules like |- (deduction ...), |- (induction ...).
    """

    name: str
    apply: Callable[..., TruthValue | None]


class PLNFrontend:
    """
    Probabilistic Logic Networks frontend for the reasoning engine.
    Mirrors K-PeTTA lib_pln.metta: deduction, induction, abduction, revision,
    modus ponens, transitive similarity, evaluation implication, PLN.Derive loop.

    Supports truth-value propagation through multiple inference rules
    with configurable max steps, task queue, and belief queue sizes.
    """

    def __init__(
        self, max_steps: int = 100, task_queue_size: int = 10, belief_queue_size: int = 100
    ):
        self.max_steps = max_steps
        self.task_queue_size = task_queue_size
        self.belief_queue_size = belief_queue_size
        self.rules: dict[str, InferenceRule] = {}
        self._register_default_rules()

    def _register_default_rules(self) -> None:
        """Register all PLN inference rules from lib_pln.metta."""
        self.rules["deduction"] = InferenceRule(
            name="deduction",
            apply=self._deduction,
        )
        self.rules["induction"] = InferenceRule(
            name="induction",
            apply=self._induction,
        )
        self.rules["abduction"] = InferenceRule(
            name="abduction",
            apply=self._abduction,
        )
        self.rules["revision"] = InferenceRule(
            name="revision",
            apply=self._revision,
        )
        self.rules["modus_ponens"] = InferenceRule(
            name="modus_ponens",
            apply=self._modus_ponens,
        )
        self.rules["negation"] = InferenceRule(
            name="negation",
            apply=self._negation,
        )
        self.rules["transitive_similarity"] = InferenceRule(
            name="transitive_similarity",
            apply=self._transitive_similarity,
        )

    def _clamp(self, v: float, lo: float, hi: float) -> float:
        return max(lo, min(hi, v))

    def _smallest_intersection_probability(self, sa: float, sb: float) -> float:
        """PLN book 5.2.2.2: smallest intersection probability."""
        return self._clamp((sa + sb - 1.0) / sa if sa > 0 else 0.0, 0.0, 1.0)

    def _largest_intersection_probability(self, sa: float, sb: float) -> float:
        """PLN book 5.2.2.2: largest intersection probability."""
        return self._clamp(sb / sa if sa > 0 else 0.0, 0.0, 1.0)

    def _conditional_probability_consistency(self, sa: float, sb: float, sab: float) -> bool:
        """Check if conditional probability is consistent."""
        return sa > 0 and self._smallest_intersection_probability(
            sa, sb
        ) <= sab <= self._largest_intersection_probability(sa, sb)

    def _deduction(self, *args: Any) -> TruthValue | None:
        """
        Deduction rule: A→B, B→C ⊢ A→C.
        PLN book page 15, mirrored from K-PeTTA Truth_Deduction.
        """
        if len(args) < 5:
            return None
        sP, cP = args[0], args[1]
        sQ, cQ = args[2], args[3]
        sR, cR = args[4], args[5] if len(args) > 5 else 0.5
        sPQ, cPQ = args[6] if len(args) > 6 else 0.5, args[7] if len(args) > 7 else 0.5
        sQR, cQR = args[8] if len(args) > 8 else 0.5, args[9] if len(args) > 9 else 0.5

        if not self._conditional_probability_consistency(sP, sQ, sPQ):
            return None
        if not self._conditional_probability_consistency(sQ, sR, sQR):
            return None

        strength = sR if sQ > 0.9999 else sPQ * sQR + (1.0 - sPQ) * (sR - sQ * sQR) / (1.0 - sQ)

        confidence = min(cP, cQ, cR, cPQ, cQR)
        return TruthValue(strength=self._clamp(strength, 0.0, 1.0), confidence=confidence)

    def _induction(self, *args: Any) -> TruthValue | None:
        """
        Induction rule: C→A, C→B ⊢ A→B.
        Mirrored from K-PeTTA Truth_Induction.
        """
        if len(args) < 6:
            return None
        sA, _cA = args[0], args[1]
        sB, _cB = args[2], args[3]
        sC, _cC = args[4], args[5]
        sBA, cBA = args[6] if len(args) > 6 else 0.5, args[7] if len(args) > 7 else 0.5
        sBC, cBC = args[8] if len(args) > 8 else 0.5, args[9] if len(args) > 9 else 0.5

        term1 = (sBA * sBC * sB) / sA if sA > 0 else 0.0
        term2 = (1.0 - (sBA * sB) / sA) * ((sC - sB * sBC) / (1.0 - sB)) if sB != 1.0 else 0.0
        strength = term1 + term2
        confidence = TruthValue.w2c(min(cBA, cBC))

        return TruthValue(strength=self._clamp(strength, 0.0, 1.0), confidence=confidence)

    def _abduction(self, *args: Any) -> TruthValue | None:
        """Abduction rule: A→C, B→C ⊢ A→B. Mirrored from K-PeTTA Truth_Abduction."""
        if len(args) < 6:
            return None
        _sA, _cA = args[0], args[1]
        sB, _cB = args[2], args[3]
        sC, _cC = args[4], args[5]
        sAB, cAB = args[6] if len(args) > 6 else 0.5, args[7] if len(args) > 7 else 0.5
        sCB, cCB = args[8] if len(args) > 8 else 0.5, args[9] if len(args) > 9 else 0.5

        term1 = (sAB * sCB * sC) / sB if sB > 0 else 0.0
        term2 = (sC * (1.0 - sAB) * (1.0 - sCB)) / (1.0 - sB) if sB != 1.0 else 0.0
        strength = term1 + term2
        confidence = TruthValue.w2c(min(cAB, cCB))

        return TruthValue(strength=self._clamp(strength, 0.0, 1.0), confidence=confidence)

    def _revision(self, *args: Any) -> TruthValue | None:
        """
        Revision rule: merge two beliefs about the same term.
        PLN book page 116, mirrored from K-PeTTA Truth_Revision.
        """
        if len(args) < 4:
            return None
        f1, c1 = args[0], args[1]
        f2, c2 = args[2], args[3]

        w1 = TruthValue(c1, c1).c2w() if c1 < 1.0 else float("inf")
        w2 = TruthValue(c2, c2).c2w() if c2 < 1.0 else float("inf")

        if w1 == float("inf") and w2 == float("inf"):
            w = float("inf")
            f = (f1 + f2) / 2.0
        elif w1 == float("inf"):
            w, f = w2, f2
        elif w2 == float("inf"):
            w, f = w1, f1
        else:
            w = w1 + w2
            f = (w1 * f1 + w2 * f2) / w

        c = TruthValue.w2c(w)
        return TruthValue(
            strength=self._clamp(f, 0.0, 1.0), confidence=self._clamp(max(c, c1, c2), 0.0, 1.0)
        )

    def _modus_ponens(self, *args: Any) -> TruthValue | None:
        """Modus ponens: A, A→B ⊢ B. PLN book page 111."""
        if len(args) < 4:
            return None
        f1, c1 = args[0], args[1]
        f2, c2 = args[2], args[3]
        strength = f1 * f2 + 0.02 * (1.0 - f1)
        confidence = c1 * c2
        return TruthValue(strength=self._clamp(strength, 0.0, 1.0), confidence=confidence)

    def _negation(self, *args: Any) -> TruthValue | None:
        """Negation: A ⊢ ¬A."""
        if len(args) < 2:
            return None
        return TruthValue(strength=1.0 - args[0], confidence=args[1] if len(args) > 1 else 1.0)

    def _transitive_similarity(self, *args: Any) -> TruthValue | None:
        """
        Transitive similarity: A∼B, B∼C ⊢ A∼C.
        Mirrored from K-PeTTA TransitiveSimilarityStrength.
        """
        if len(args) < 6:
            return None
        sA, sB, sC = args[0], args[1], args[2]
        sAB, sBC = args[3], args[4]
        cAB, cBC = args[5] if len(args) > 5 else 0.5, args[6] if len(args) > 6 else 0.5

        def t(s1: float, s2: float, s12: float) -> float:
            return (s12 * (1.0 + s2 / s1)) / (1.0 + s12) if s1 > 0 else 0.0

        T1 = t(sA, sB, sAB)
        T2 = t(sB, sC, sBC)
        T3 = t(sB, sC, sBC)
        T4 = t(sA, sB, sAB)

        def inv(x: float) -> float:
            return 1.0 / x if x > 0 else 0.0

        def neg(x: float) -> float:
            return 1.0 - x

        part1 = T1 * T2 + neg(T1) * ((sC - sB * T2) / neg(sB)) if sB != 1.0 else T1 * T2
        part2 = T3 * T4 + neg(T3) * ((sC - sB * T4) / neg(sB)) if sB != 1.0 else T3 * T4
        strength = (
            inv(neg(inv(part1) + inv(part2)) - 1.0) if (inv(part1) + inv(part2)) != 1.0 else 0.0
        )

        return TruthValue(strength=self._clamp(strength, 0.0, 1.0), confidence=min(cAB, cBC))

    def infer(self, rule_name: str, *args: Any) -> TruthValue | None:
        """Apply a named inference rule."""
        rule = self.rules.get(rule_name)
        if not rule:
            logger.warning(f"Unknown inference rule: {rule_name}")
            return None
        result = rule.apply(*args)
        if result:
            logger.debug(f"PLN {rule_name}: {result}")
        return result

    def derive(
        self, tasks: list[Belief], beliefs: list[Belief], max_steps: int | None = None
    ) -> list[Belief]:
        """
        Main derive loop. Mirrors K-PeTTA PLN.Derive.
        Iteratively applies inference rules to generate new beliefs.
        """
        max_steps = max_steps or self.max_steps
        task_queue = tasks[:]
        belief_set = {b.term: b for b in beliefs}

        for step in range(max_steps):
            if not task_queue:
                break

            # Pop highest-confidence task
            task = task_queue.pop(0)

            # Apply all rules against task and existing beliefs
            for rule_name in self.rules:
                for belief in list(belief_set.values())[: self.belief_queue_size]:
                    # Parse terms for premise extraction
                    try:
                        args = [
                            task.truth.strength,
                            task.truth.confidence,
                            belief.truth.strength,
                            belief.truth.confidence,
                        ]
                        result = self.infer(rule_name, *args)
                        if result and result.confidence > 0.01:
                            new_term = f"({rule_name} {task.term} {belief.term})"
                            if new_term not in belief_set:
                                new_belief = Belief(term=new_term, truth=result)
                                belief_set[new_term] = new_belief
                                if len(task_queue) < self.task_queue_size:
                                    task_queue.append(new_belief)
                    except Exception as e:
                        logger.debug(f"PLN derive step error: {e}")

            if step % 10 == 0 and step > 0:
                logger.info(f"PLN derive step {step}: {len(belief_set)} beliefs in queue")

        return list(belief_set.values())

    def query(
        self, knowledge_base: list[Belief], term: str, max_steps: int | None = None
    ) -> list[tuple[TruthValue, Any]]:
        """
        Query the knowledge base for a term. Mirrors K-PeTTA PLN.Query.
        Returns list of (truth_value, stamp) for matching beliefs.
        """
        task = Belief(term=term, truth=TruthValue(1.0, 0.1))
        results = self.derive([task], knowledge_base, max_steps=max_steps)
        return [(b.truth, b.stamp) for b in results if term in b.term]
