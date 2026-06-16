"""
Analytic Reality Closure (ARC) metric.

ARC is achieved when:
1. Jacobi Scars are renormalized by Birkhoff factorization.
2. Ghost residues form a usable basis for torsion-space re-seeding.
3. Adjoint functor isomorphism holds to machine precision.
4. Modal logic fixpoint / autopoietic closure is reached.
5. Phase-field coherence remains high across the current manifold.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np

from reality_compiler.operators.topological import BirkhoffFactorization


@dataclass(frozen=True)
class ARCExternalFeedback:
    """User or session feedback used to falsify ARC against real-world usefulness."""

    user_found_output_useful: bool = False
    user_followed_recommendation: bool = False
    contradiction_resolved: bool = False
    trace_reviewed: bool = False
    session_completed: bool = False


@dataclass(frozen=True)
class ARCComponent:
    """Single ARC component score."""

    name: str
    score: float
    evidence: dict[str, Any]


@dataclass(frozen=True)
class ARCScore:
    """Aggregate ARC score."""

    overall: float
    components: dict[str, ARCComponent]


class ARCMetric:
    """Compute the Analytic Reality Closure score for a compiler or pipeline context."""

    def compute_arc_score(self, compiler: Any) -> ARCScore:
        """Compute ARC from a RealityCompiler instance."""
        return ARCScore(
            overall=self._geometric_mean(
                [
                    self._check_birkhoff_convergence(compiler),
                    self._check_ghost_basis(compiler),
                    self._check_adjoint_precision(compiler),
                    self._check_loeb_stability(compiler),
                    self._check_phase_coherence(compiler),
                ]
            ),
            components={
                "jacobi_renormalization": self._check_birkhoff_convergence(compiler),
                "ghost_basis_completeness": self._check_ghost_basis(compiler),
                "adjoint_isomorphism": self._check_adjoint_precision(compiler),
                "modal_fixpoint": self._check_loeb_stability(compiler),
                "phase_coherence": self._check_phase_coherence(compiler),
            },
        )

    def compute_from_context(self, ctx: Any) -> ARCScore:
        """Compute ARC directly from a PipelineContext."""
        return ARCScore(
            overall=self._geometric_mean(
                [
                    self._birkhoff_score_from_matrix(ctx.torsion_tensor.matrix),
                    self._ghost_score_from_manager(ctx.ghost_trace_manager),
                    ARCComponent("adjoint_isomorphism", 1.0, {"status": "proxy"}),
                    self._modal_score_from_result(ctx.result),
                    self._phase_score_from_kappa(ctx.kappa_update),
                ]
            ),
            components={
                "jacobi_renormalization": self._birkhoff_score_from_matrix(
                    ctx.torsion_tensor.matrix
                ),
                "ghost_basis_completeness": self._ghost_score_from_manager(ctx.ghost_trace_manager),
                "adjoint_isomorphism": ARCComponent(
                    "adjoint_isomorphism", 1.0, {"status": "proxy"}
                ),
                "modal_fixpoint": self._modal_score_from_result(ctx.result),
                "phase_coherence": self._phase_score_from_kappa(ctx.kappa_update),
            },
        )

    def compute_from_result(
        self, result: Any, feedback: ARCExternalFeedback | None = None
    ) -> ARCScore:
        """Compute ARC from a stable CompileResult or legacy dict."""
        raw = result.raw_result if hasattr(result, "raw_result") else result
        return ARCScore(
            overall=self._geometric_mean(
                [
                    self._birkhoff_score_from_dict(raw),
                    self._ghost_score_from_report(raw),
                    self._adjoint_score_from_contract(result),
                    self._modal_score_from_contract(result),
                    self._phase_score_from_contract(result),
                    self._external_score(feedback),
                ]
            ),
            components={
                "jacobi_renormalization": self._birkhoff_score_from_dict(raw),
                "ghost_basis_completeness": self._ghost_score_from_report(raw),
                "adjoint_isomorphism": self._adjoint_score_from_contract(result),
                "modal_fixpoint": self._modal_score_from_contract(result),
                "phase_coherence": self._phase_score_from_contract(result),
                "external_validation": self._external_score(feedback),
            },
        )

    def _birkhoff_score_from_dict(self, result: dict[str, Any]) -> ARCComponent:
        ratio = float(result.get("Birkhoff_Convergence_Ratio", 0.0) or 0.0)
        score = min(ratio / 10.0, 1.0)
        return ARCComponent("jacobi_renormalization", score, {"ratio": ratio})

    def _ghost_score_from_report(self, result: dict[str, Any]) -> ARCComponent:
        glitch_report = result.get("Glitchon_Report", {})
        if isinstance(glitch_report, dict) and glitch_report:
            return ARCComponent("ghost_basis_completeness", 0.8, {"glitch_report": "present"})
        return ARCComponent("ghost_basis_completeness", 1.0, {"glitch_report": "absent"})

    def _adjoint_score_from_contract(self, result: Any) -> ARCComponent:
        raw = result.raw_result if hasattr(result, "raw_result") else result
        routing_scores = raw.get("Routing_Alignment_Scores", {}) if isinstance(raw, dict) else {}
        if isinstance(routing_scores, dict) and routing_scores:
            mean_alignment = float(np.mean([float(v) for v in routing_scores.values()]))
            return ARCComponent(
                "adjoint_isomorphism",
                1.0 / (1.0 + mean_alignment),
                {"mean_alignment": mean_alignment},
            )
        return ARCComponent("adjoint_isomorphism", 0.75, {"status": "proxy"})

    def _modal_score_from_contract(self, result: Any) -> ARCComponent:
        raw = result.raw_result if hasattr(result, "raw_result") else result
        closure = raw.get("Autopoietic_Closure") if isinstance(raw, dict) else None
        score = 1.0 if closure == "VERIFIED" else 0.85
        return ARCComponent("modal_fixpoint", score, {"closure": closure})

    def _phase_score_from_contract(self, result: Any) -> ARCComponent:
        raw = result.raw_result if hasattr(result, "raw_result") else result
        kappa = raw.get("Semantic_Curvature_κ", 0.0) if isinstance(raw, dict) else 0.0
        return self._phase_score_from_kappa(float(kappa or 0.0))

    def _external_score(self, feedback: ARCExternalFeedback | None) -> ARCComponent:
        if feedback is None:
            return ARCComponent("external_validation", 0.5, {"status": "not_provided"})
        signals = [
            feedback.user_found_output_useful,
            feedback.user_followed_recommendation,
            feedback.contradiction_resolved,
            feedback.trace_reviewed,
            feedback.session_completed,
        ]
        score = sum(bool(signal) for signal in signals) / len(signals)
        return ARCComponent("external_validation", score, {"signals": signals})

    def _check_birkhoff_convergence(self, compiler: Any) -> ARCComponent:
        matrix = compiler.memory_lattice.anchors.get(
            compiler.memory_lattice.get_latest_anchor_id(), {}
        ).get("Hecke_Eigensheaf")
        if matrix is None:
            return ARCComponent("jacobi_renormalization", 0.5, {"status": "no_anchor"})
        return self._birkhoff_score_from_matrix(np.asarray(matrix, dtype=np.float64))

    def _birkhoff_score_from_matrix(self, matrix: np.ndarray) -> ARCComponent:
        ratio = BirkhoffFactorization.convergence_ratio(matrix)
        score = min(ratio / 10.0, 1.0)
        return ARCComponent("jacobi_renormalization", score, {"ratio": ratio})

    def _check_ghost_basis(self, compiler: Any) -> ARCComponent:
        return self._ghost_score_from_manager(compiler.ghost_trace_manager)

    def _ghost_score_from_manager(self, manager: Any) -> ARCComponent:
        count = len(getattr(manager, "ghost_traces", []))
        score = 1.0 if count == 0 else min(count / 5.0, 1.0)
        return ARCComponent("ghost_basis_completeness", score, {"ghost_count": count})

    def _check_adjoint_precision(self, compiler: Any) -> ARCComponent:
        gaps = compiler.monitor_adjoint_convergence()
        avg_gap = float(np.mean(list(gaps.values()))) if gaps else 0.0
        score = 1.0 / (1.0 + avg_gap)
        return ARCComponent("adjoint_isomorphism", score, {"average_gap": avg_gap})

    def _check_loeb_stability(self, compiler: Any) -> ARCComponent:
        return ARCComponent("modal_fixpoint", 0.75, {"status": "proxy"})

    def _check_phase_coherence(self, compiler: Any) -> ARCComponent:
        return self._phase_score_from_kappa(getattr(compiler, "kappa_update", 0.0))

    def _modal_score_from_result(self, result: dict[str, Any]) -> ARCComponent:
        closure = result.get("Autopoietic_Closure")
        score = 1.0 if closure == "VERIFIED" else 0.75
        return ARCComponent("modal_fixpoint", score, {"closure": closure})

    def _phase_score_from_kappa(self, kappa_update: float) -> ARCComponent:
        score = 1.0 / (1.0 + abs(float(kappa_update)) / 100.0)
        return ARCComponent("phase_coherence", score, {"kappa_update": float(kappa_update)})

    @staticmethod
    def _geometric_mean(values: list[ARCComponent]) -> float:
        scores = [max(component.score, 0.0) for component in values]
        if not scores:
            return 0.0
        return float(math.exp(sum(math.log(max(score, 1e-12)) for score in scores) / len(scores)))
