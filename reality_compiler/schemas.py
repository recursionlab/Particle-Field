"""
Stable product contracts for RealityCompiler.

These schemas are the integration boundary for the compiler, MCP server,
dashboard, VS Code extension, tests, and future state store. The symbolic
RealityCompiler internals may evolve, but this contract should remain stable.
"""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal, cast
from uuid import uuid4

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from reality_compiler.serialization import to_jsonable
from reality_compiler.types import JSONValue, RealityAxis


class CompileRequest(BaseModel):
    """Stable request contract for compiling human intent."""

    model_config = ConfigDict(extra="forbid")

    input_signal: str = Field(min_length=1, max_length=100_000)
    is_rerun: bool = False
    reseed_payload: dict[str, JSONValue] | None = None
    pipeline_name: str = "compiler"

    @field_validator("input_signal")
    @classmethod
    def validate_input_signal(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("input_signal must contain at least one non-whitespace character")
        return value


class RealityAxisSnapshot(BaseModel):
    """JSON-safe snapshot of the FEP+ RealityAxis."""

    obj_subj: float = 0.0
    priv_pub: float = 0.0
    var_inv: float = 0.0
    pres_ext: float = 0.0

    @classmethod
    def from_axis(cls, axis: RealityAxis) -> RealityAxisSnapshot:
        return cls(
            obj_subj=axis.obj_subj,
            priv_pub=axis.priv_pub,
            var_inv=axis.var_inv,
            pres_ext=axis.pres_ext,
        )


class SemanticPhoton(BaseModel):
    """Intent particle extracted during lexical unification."""

    token: str
    operator_label: str | None = None
    functional_logic: str | None = None
    axis: str
    charge: float
    axis_value_after: float
    rationale: str


class AeonicRefractionReport(BaseModel):
    """Structured report emitted by the ΞAeonicShard stage."""

    status: str
    spectral_maslov_index: float = Field(default=0.875, ge=0.0, le=1.0)
    pre_refraction_gap: float
    post_refraction_gap: float
    routing_target: str | None = None
    routing_distance: float | None = None
    routing_alignment_scores: dict[str, float] = Field(default_factory=dict)
    reality_axis: RealityAxisSnapshot


class MetricSnapshot(BaseModel):
    """Single metric measurement with evidence."""

    name: str
    value: float
    evidence: dict[str, JSONValue] = Field(default_factory=dict)
    timestamp: str = Field(
        default_factory=lambda: datetime.now(UTC).isoformat().replace("+00:00", "Z")
    )


class TraceEvent(BaseModel):
    """Structured pipeline event for traceability and debugging."""

    event_id: str = Field(default_factory=lambda: f"evt-{uuid4().hex[:12]}")
    event_type: Literal[
        "pipeline_started",
        "stage_started",
        "stage_completed",
        "stage_failed",
        "glitchon_detected",
        "fold_transition_triggered",
        "memory_anchored",
        "ghost_trace_stored",
        "pipeline_completed",
        "pipeline_failed",
        "rerun_started",
    ]
    timestamp: str = Field(
        default_factory=lambda: datetime.now(UTC).isoformat().replace("+00:00", "Z")
    )
    pipeline_run_id: str
    stage_name: str | None = None
    input_signal: str | None = None
    payload: dict[str, JSONValue] = Field(default_factory=dict)
    metadata: dict[str, JSONValue] = Field(default_factory=dict)


class BirkhoffRecovery(BaseModel):
    """Typed structure for Birkhoff renormalization results."""

    status: str
    recovery_method: str
    polar_residue_norm: float
    stability_status: str | None = None


class PrionReport(BaseModel):
    """Report on recursive prion signals (self-modifying logic attempts)."""

    status: str
    detected: bool
    target_axioms: list[str] = Field(default_factory=list)
    mitigation: str | None = None


class MVVector(BaseModel):
    """Multi-Value Metric Vector from the ROE kernel."""

    uncertainty: float = 0.0
    stability: float = 0.0
    fusion: float = 0.0
    lacuna: float = 0.0
    score: float = 0.0
    invariant: float | None = None


class Evaluation(BaseModel):
    """Structured evaluation containing the MVVector and significance."""

    mv: MVVector = Field(default_factory=MVVector)
    sig: float = 0.0


class TopologicalAuditReport(BaseModel):
    """Typed structure for topological audit results."""

    status: str
    corrections: list[str] = Field(default_factory=list)


class RecoveryReport(BaseModel):
    """Typed structure for the recovery_audit field."""

    topological: TopologicalAuditReport | None = None
    birkhoff: BirkhoffRecovery | None = None
    stability_check: dict[str, JSONValue] | None = None


class UIProjection(BaseModel):
    """Data structures optimized for Generative UI rendering."""

    torsion_tilt: float = 0.0  # Angle for UI 'twisting'
    complexity_depth: int = 0
    particle_cloud: list[dict[str, Any]] = Field(default_factory=list)
    lattice_coordinates: list[float] = Field(default_factory=list)


class CompileResult(BaseModel):
    """
    Stable result contract for RealityCompiler.

    Plain-language fields are first-class for product trust. Symbolic fields are
    retained in ``raw_result`` and are re-emitted by ``to_legacy_dict()`` for
    backward compatibility with existing tests and integrations.
    """

    model_config = ConfigDict(extra="allow", populate_by_name=True)

    run_id: str = Field(default_factory=lambda: f"run-{uuid4().hex[:12]}")
    trace_id: str = Field(default_factory=lambda: f"trc-{uuid4().hex[:8]}")
    summary: str
    main_contradiction: str | None = None
    uncertainty: str = "No explicit uncertainty detected from the current trace."
    user_facing_explanation: str = ""
    dashboard_card: dict[str, JSONValue] = Field(default_factory=dict)
    confidence_score: float = Field(ge=0.0, le=1.0)
    evidence: list[str] = Field(default_factory=list)
    recommended_next_action: str
    recovery_audit: RecoveryReport = Field(default_factory=RecoveryReport)
    raw_result: dict[str, JSONValue] = Field(default_factory=dict)
    evaluation: Evaluation | None = None
    ui_projection: UIProjection | None = None
    prion_defense: PrionReport | None = None

    morse_metrics: dict[str, JSONValue] = Field(default_factory=dict)
    symplectic_energy: float = 0.0
    anchor_id: str | None = None
    system_signature: str | None = None
    lagrangian_l_d: float = 0.0
    reconstruction_gap: float = 0.0
    semantic_curvature_kappa: float = 0.0
    birkhoff_convergence_ratio: float = 0.0
    zero_divisor_residue: float = 0.0
    field_emergence: str | None = None
    glitchon_report: dict[str, JSONValue] = Field(default_factory=dict)
    current_eta_parameter: float = 0.0
    reality_axis: RealityAxisSnapshot = Field(default_factory=RealityAxisSnapshot)
    semantic_photons: list[SemanticPhoton] = Field(default_factory=list)
    routing_target: str | None = None
    routing_alignment_scores: dict[str, float] = Field(default_factory=dict)
    aeonic_refraction: AeonicRefractionReport | None = None
    still_whirl_airss: float = Field(default=0.0, ge=0.0, le=1.0)
    still_whirl_airss_report: dict[str, JSONValue] = Field(default_factory=dict)
    memory_state: dict[str, JSONValue] | None = None
    status: str = ""
    is_rerun_after_glitchon: bool = False
    post_glitchon_rerun: CompileResult | None = None
    bott_periodicity_regime: str | None = None
    complexity_metric: float = 0.0

    @model_validator(mode="after")
    def ensure_summary(self) -> CompileResult:
        if not self.summary:
            self.summary = (
                f"Reality compilation completed with emergence {self.field_emergence} "
                f"and L_D score {self.lagrangian_l_d:.4f}."
            )
        if not self.recommended_next_action:
            self.recommended_next_action = (
                "Review the trace and inspect the highest-confidence contradiction or uncertainty."
            )
        return self

    @classmethod
    def from_legacy_result(cls, result: dict[str, Any]) -> CompileResult:
        """Build a stable CompileResult from the existing symbolic result dict."""
        raw = _json_ready_dict(result)
        glitch_report = _json_ready_dict(raw.get("Glitchon_Report", {}))
        axis_raw = _json_ready_dict(raw.get("Reality_Axis") or raw.get("Reality_Axes", {}))
        photons_raw = raw.get("Semantic_Photons", [])
        aeonic_raw = _json_ready_dict(raw.get("Aeonic_Refraction", {}))
        bott_periodicity_regime = _optional_str(raw.get("Bott_Periodicity_Regime"))
        complexity_metric = _float(raw.get("Complexity_Metric"))
        evaluation_raw = _json_ready_dict(raw.get("Evaluation", {}))
        morse_raw = _json_ready_dict(raw.get("Morse_K_Mining", {}))
        symplectic_raw = _json_ready_dict(raw.get("Symplectic_Flow", {}))
        memory_state = _json_ready_dict(raw.get("Memory_State", {})) or None
        prion_raw = raw.get("Prion_Defense_Report", {"status": "PASS", "detected": False})
        recovery_report_raw = raw.get("Recovery_Audit", {})
        field_emergence = _optional_str(raw.get("Field_Emergence"))
        routing_target = _optional_str(raw.get("Routing_Target"))
        routing_alignment_scores = _float_dict(raw.get("Routing_Alignment_Scores", {}))

        lagrangian = _float(raw.get("Lagrangian_L_D", 0.0))
        gap = _float(raw.get("Reconstruction_Gap", 0.0))
        curvature = _float(raw.get("Semantic_Curvature_κ", 0.0))
        airss = _float(raw.get("Still_Whirl_AIRSS", 0.0))

        if glitch_report:
            main_contradiction = "Glitchon fold transition triggered."
            recommended_next_action = (
                "Inspect the Glitchon report and rerun with the stabilized frame."
            )
        elif gap > 1.0:
            main_contradiction = "Reconstruction gap indicates unresolved semantic tension."
            recommended_next_action = (
                "Review evidence and reduce the reconstruction gap before relying on the result."
            )
        else:
            main_contradiction = None
            recommended_next_action = (
                "Inspect the trace and use the recommended next action for the current intent."
            )

        confidence = _float(raw.get("Confidence_Score"))
        if confidence == 0.0:
            confidence = 1.0 / (1.0 + abs(gap) / 10.0)

        evidence = _string_list(raw.get("Evidence"))
        if not evidence:
            evidence = [
                f"L_D={lagrangian:.4f}",
                f"Reconstruction gap={gap:.4f}",
                f"Field emergence={raw.get('Field_Emergence', 'unknown')}",
            ]

        summary = _optional_str(raw.get("Summary"))
        if summary is None:
            summary = (
                f"Reality compilation produced {raw.get('Field_Emergence', 'Stabilon')} "
                f"with L_D={lagrangian:.4f}, gap={gap:.4f}, and curvature={curvature:.4f}."
            )

        semantic_photons = [
            SemanticPhoton(
                token=str(photon.get("token", "")),
                operator_label=_optional_str(photon.get("operator_label")),
                functional_logic=_optional_str(photon.get("functional_logic")),
                axis=str(photon.get("axis", "unknown")),
                charge=_float(photon.get("charge", 0.0)),
                axis_value_after=_float(photon.get("axis_value_after", 0.0)),
                rationale=str(photon.get("rationale", "")),
            )
            for photon in cast(list[Any], photons_raw)
            if isinstance(photon, dict)
        ]

        aeonic_refraction = _parse_aeonic_refraction(aeonic_raw)
        post_raw = raw.get("Post_Glitchon_Rerun")
        post_rerun = cls.from_legacy_result(post_raw) if isinstance(post_raw, dict) else None

        return cls(
            trace_id=_optional_str(raw.get("Trace_ID")) or f"trc-{uuid4().hex[:8]}",
            summary=summary,
            main_contradiction=main_contradiction,
            uncertainty=_optional_str(raw.get("Uncertainty"))
            or _derive_uncertainty(gap, curvature, glitch_report),
            user_facing_explanation=_optional_str(raw.get("User_Facing_Explanation"))
            or _derive_user_facing_explanation(lagrangian, gap, curvature, field_emergence),
            dashboard_card=_derive_dashboard_card(
                lagrangian=lagrangian,
                gap=gap,
                curvature=curvature,
                airss=airss,
                field_emergence=field_emergence,
                routing_target=routing_target,
            ),
            confidence_score=confidence,
            evidence=evidence,
            recommended_next_action=recommended_next_action,
            recovery_audit=RecoveryReport.model_validate(recovery_report_raw)
            if recovery_report_raw
            else RecoveryReport(),
            evaluation=Evaluation.model_validate(evaluation_raw) if evaluation_raw else None,
            raw_result=raw,
            prion_defense=PrionReport.model_validate(prion_raw),
            morse_metrics=morse_raw,
            symplectic_energy=_float(symplectic_raw.get("hamiltonian_energy", 0.0)),
            ui_projection=UIProjection(
                torsion_tilt=float(np.tanh(curvature / 10.0)),
                complexity_depth=int(_float(raw.get("Recursive_Depth_Index", 0))),
                lattice_coordinates=[lagrangian, gap, curvature],
            ),
            anchor_id=_optional_str(raw.get("Anchor_ID")),
            system_signature=_optional_str(raw.get("System_Signature")),
            lagrangian_l_d=lagrangian,
            reconstruction_gap=gap,
            semantic_curvature_kappa=curvature,
            birkhoff_convergence_ratio=_float(raw.get("Birkhoff_Convergence_Ratio", 0.0)),
            zero_divisor_residue=_float(raw.get("Zero_Divisor_Residue", 0.0)),
            field_emergence=_optional_str(raw.get("Field_Emergence")),
            glitchon_report=glitch_report,
            current_eta_parameter=_float(raw.get("Current_Eta_Parameter", 0.0)),
            reality_axis=RealityAxisSnapshot(**_float_dict(axis_raw)),
            semantic_photons=semantic_photons,
            routing_target=routing_target,
            routing_alignment_scores=routing_alignment_scores,
            aeonic_refraction=aeonic_refraction,
            still_whirl_airss=airss,
            still_whirl_airss_report=_json_ready_dict(raw.get("Still_Whirl_AIRSS_Report", {})),
            memory_state=memory_state,
            status=_optional_str(raw.get("Status")) or "Reality Compiled from Structural Fractures",
            is_rerun_after_glitchon=bool(raw.get("Is_Rerun_After_Glitchon", False)),
            post_glitchon_rerun=post_rerun,
            bott_periodicity_regime=bott_periodicity_regime,
            complexity_metric=complexity_metric,
        )

    def __iter__(self) -> Any:
        """Yield legacy key/value pairs for compatibility with dict-style consumers."""
        return iter(self.to_legacy_dict().items())

    def __getitem__(self, key: str) -> Any:
        """Return legacy result values by symbolic key for backward compatibility."""
        return self.to_legacy_dict()[key]

    def __contains__(self, key: object) -> bool:
        """Return True when a legacy symbolic key is present."""
        return isinstance(key, str) and key in self.to_legacy_dict()

    def model_dump(self, *args: Any, **kwargs: Any) -> dict[str, Any]:
        """Return a JSON-safe stable contract dump."""
        return cast(dict[str, Any], to_jsonable(super().model_dump(*args, **kwargs)))

    def to_legacy_dict(self) -> dict[str, Any]:
        """Return the compatibility dict used by existing tests and integrations."""
        payload = dict(self.raw_result)
        payload.update(
            {
                "Trace_ID": self.trace_id,
                "Summary": self.summary,
                "Main_Contradiction": self.main_contradiction,
                "Uncertainty": self.uncertainty,
                "User_Facing_Explanation": self.user_facing_explanation,
                "Dashboard_Card": self.dashboard_card,
                "Confidence_Score": self.confidence_score,
                "Evidence": self.evidence,
                "Recommended_Next_Action": self.recommended_next_action,
                "Anchor_ID": self.anchor_id,
                "System_Signature": self.system_signature,
                "Lagrangian_L_D": self.lagrangian_l_d,
                "Reconstruction_Gap": self.reconstruction_gap,
                "Semantic_Curvature_κ": self.semantic_curvature_kappa,
                "Birkhoff_Convergence_Ratio": self.birkhoff_convergence_ratio,
                "Adjoint_Convergence_Gap": self.raw_result.get("Adjoint_Convergence_Gap"),
                "Semantic_Shear": self.raw_result.get("Semantic_Shear"),
                "Recursive_Depth_Index": self.raw_result.get("Recursive_Depth_Index"),
                "Reality_Axes": self.reality_axis.model_dump(),
                "Topological_Audit": self.raw_result.get("Topological_Audit"),
                "Field_Emergence": self.field_emergence,
                "Glitchon_Report": self.glitchon_report,
                "Current_Eta_Parameter": self.current_eta_parameter,
                "Reality_Axis": self.reality_axis.model_dump(),
                "Semantic_Photons": [photon.model_dump() for photon in self.semantic_photons],
                "Bott_Periodicity_Regime": self.bott_periodicity_regime,
                "Complexity_Metric": self.complexity_metric,
                "Evaluation": self.evaluation.model_dump() if self.evaluation else None,
                "Prion_Defense_Report": self.prion_defense.model_dump()
                if self.prion_defense
                else None,
                "Routing_Target": self.routing_target,
                "Routing_Alignment_Scores": self.routing_alignment_scores,
                "Aeonic_Refraction": self.aeonic_refraction.model_dump()
                if self.aeonic_refraction
                else None,
                "Still_Whirl_AIRSS": self.still_whirl_airss,
                "Still_Whirl_AIRSS_Report": self.still_whirl_airss_report,
                "Memory_State": self.memory_state,
                "Recovery_Audit": self.recovery_audit.model_dump(),
                "Is_Rerun_After_Glitchon": self.is_rerun_after_glitchon,
            }
        )
        if self.post_glitchon_rerun is not None:
            payload["Post_Glitchon_Rerun"] = self.post_glitchon_rerun.to_legacy_dict()
        return payload


def _derive_uncertainty(gap: float, curvature: float, glitch_report: dict[str, JSONValue]) -> str:
    """Derive a plain-language uncertainty statement from trace metrics."""
    if glitch_report:
        return "A Glitchon fold was detected, so the result should be treated as a stabilized rerun rather than final truth."
    if gap > 1.0:
        return "The reconstruction gap is elevated, indicating unresolved semantic tension."
    if abs(curvature) > 10.0:
        return "Curvature is high, indicating the manifold may be sensitive to small input changes."
    return "No explicit uncertainty detected from the current trace."


def _derive_user_facing_explanation(
    lagrangian: float,
    gap: float,
    curvature: float,
    field_emergence: str | None,
) -> str:
    """Create a concise explanation suitable for non-specialist users."""
    emergence = field_emergence or "Stabilon"
    if gap > 1.0 and abs(curvature) > 10.0:
        return (
            f"The compiler found a strong recursive pattern ({emergence}), but the reconstruction gap "
            f"({gap:.4f}) and curvature ({curvature:.4f}) suggest the conclusion should be inspected "
            "before being treated as final."
        )
    if gap > 1.0:
        return (
            f"The compiler produced {emergence}, but the reconstruction gap ({gap:.4f}) means some "
            "semantic tension remains unresolved."
        )
    if abs(curvature) > 10.0:
        return (
            f"The compiler produced {emergence} with high curvature ({curvature:.4f}), so small changes "
            "in the input may noticeably change the result."
        )
    return (
        f"The compiler produced {emergence} with L_D={lagrangian:.4f}. The trace is stable enough "
        "to use as a decision aid, while still preserving the full evidence trail."
    )


def _derive_dashboard_card(
    lagrangian: float,
    gap: float,
    curvature: float,
    airss: float,
    field_emergence: str | None,
    routing_target: str | None,
) -> dict[str, JSONValue]:
    """Create a compact dashboard-ready card with status and key metrics."""
    status = "stable"
    if gap > 1.0 or abs(curvature) > 10.0:
        status = "inspect"
    if airss < 0.35:
        status = "low-confidence"
    return {
        "status": status,
        "title": field_emergence or "Reality compilation",
        "lagrangian_l_d": lagrangian,
        "reconstruction_gap": gap,
        "semantic_curvature_kappa": curvature,
        "still_whirl_airss": airss,
        "routing_target": routing_target or "unrouted",
    }


def _parse_aeonic_refraction(raw: dict[str, JSONValue]) -> AeonicRefractionReport | None:
    if not raw:
        return None

    axis_raw = raw.get("reality_axis", {})
    routing_scores_raw = raw.get("routing_alignment_scores", {})
    return AeonicRefractionReport(
        status=str(raw.get("status", "UNKNOWN")),
        spectral_maslov_index=_float(raw.get("spectral_maslov_index", 0.875)),
        pre_refraction_gap=_float(raw.get("pre_refraction_gap", 0.0)),
        post_refraction_gap=_float(raw.get("post_refraction_gap", 0.0)),
        routing_target=_optional_str(raw.get("routing_target")),
        routing_distance=_float(raw.get("routing_distance")) if "routing_distance" in raw else None,
        routing_alignment_scores=_float_dict(routing_scores_raw),
        reality_axis=RealityAxisSnapshot(**_float_dict(axis_raw)),
    )


def _json_ready_dict(value: Any) -> dict[str, JSONValue]:
    if not isinstance(value, dict):
        return {}
    return cast(dict[str, JSONValue], {str(k): _json_ready(v) for k, v in value.items()})


def _float_dict(value: Any) -> dict[str, float]:
    if not isinstance(value, dict):
        return {}
    return {str(key): _float(val) for key, val in value.items()}


def _json_ready(value: Any) -> JSONValue:
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    if isinstance(value, dict):
        return {str(k): _json_ready(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_ready(v) for v in value]
    return str(value)


def _optional_str(value: Any) -> str | None:
    return value if isinstance(value, str) and value else None


def _float(value: Any) -> float:
    try:
        return float(value)
    except (TypeError, ValueError):
        return 0.0


def _string_list(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(item) for item in value]
    if isinstance(value, str) and value:
        return [value]
    return []
