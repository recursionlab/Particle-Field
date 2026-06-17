from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import plotly.graph_objects as go
import streamlit as st
from pydantic import ValidationError

from reality_compiler.schemas import CompileResult
from reality_compiler.serialization import load_json


@dataclass(frozen=True)
class DashboardRow:
    run_id: str
    created_at: str
    request: dict[str, Any]
    result: CompileResult
    metrics: list[dict[str, Any]]

    @property
    def summary(self) -> str:
        return self.result.summary

    @property
    def status(self) -> str:
        return (
            self.result.dashboard_card.get("status", "unknown")
            if isinstance(self.result.dashboard_card, dict)
            else "unknown"
        )

    @property
    def confidence(self) -> float:
        return self.result.confidence_score

    @property
    def contradiction(self) -> float:
        return self.result.reconstruction_gap

    @property
    def emergence(self) -> str:
        return self.result.field_emergence or "unknown"


def load_sqlite_rows(state_path: Path, limit: int = 100) -> list[DashboardRow]:
    """Load stable RealityCompiler rows from SQLite state."""
    if not state_path.exists():
        return []

    conn = sqlite3.connect(state_path)
    conn.row_factory = sqlite3.Row
    try:
        rows = conn.execute(
            """
            SELECT r.id, r.created_at, r.request_json, r.result_json
            FROM runs r
            ORDER BY datetime(r.created_at) DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

        dashboard_rows: list[DashboardRow] = []
        for row in rows:
            try:
                request = load_json(row["request_json"])
                raw_result = load_json(row["result_json"])
                result = CompileResult.model_validate(raw_result)
                metrics = []
                metric_rows = conn.execute(
                    "SELECT name, value, evidence_json FROM metrics WHERE run_id = ? ORDER BY created_at",
                    (row["id"],),
                ).fetchall()
                metrics.extend(
                    {
                        "name": metric["name"],
                        "value": metric["value"],
                        "evidence": load_json(metric["evidence_json"]),
                    }
                    for metric in metric_rows
                )
                dashboard_rows.append(
                    DashboardRow(
                        run_id=row["id"],
                        created_at=row["created_at"],
                        request=request,
                        result=result,
                        metrics=metrics,
                    )
                )
            except (ValueError, ValidationError, KeyError):
                continue
        return dashboard_rows
    finally:
        conn.close()


def load_legacy_rows(state_path: Path) -> list[dict[str, Any]]:
    """Load legacy QRFT state for backward compatibility."""
    if not state_path.exists():
        return []
    return load_json(state_path).get("turns", [])


def build_signature_figure(row: DashboardRow | None) -> go.Figure:
    if row is None:
        fig = go.Figure()
        fig.update_layout(title="No compiled rows yet")
        return fig

    particles = (
        row.result.raw_result.get("Particles", {})
        if isinstance(row.result.raw_result, dict)
        else {}
    )
    categories = list(particles.keys()) if isinstance(particles, dict) else []
    values = [float(particles[key]) for key in categories] if isinstance(particles, dict) else []
    fig = go.Figure(
        data=go.Scatterpolar(
            r=values or [0],
            theta=categories or ["none"],
            fill="toself",
            line_color="#00d4ff",
        )
    )
    fig.update_layout(
        polar={"radialaxis": {"visible": True, "range": [0, max(1, max(values) if values else 1)]}},
        showlegend=False,
        title="Current Particle Signature",
    )
    return fig


def build_lagrangian_figure(rows: list[DashboardRow]) -> go.Figure:
    if not rows:
        fig = go.Figure()
        fig.update_layout(title="No lagrangian history")
        return fig

    ordered = list(reversed(rows))
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=list(range(1, len(ordered) + 1)),
            y=[row.result.lagrangian_l_d for row in ordered],
            mode="lines+markers",
            name="L_D",
            line={"color": "#8800ff"},
        )
    )
    fig.update_layout(
        height=300, margin={"l": 0, "r": 0, "t": 0, "b": 0}, title="Lagrangian Health Trend"
    )
    return fig


def build_drift_figure(rows: list[DashboardRow]) -> go.Figure:
    if not rows:
        fig = go.Figure()
        fig.update_layout(title="No drift history")
        return fig

    ordered = list(reversed(rows))
    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            x=list(range(1, len(ordered) + 1)),
            y=[row.result.reconstruction_gap for row in ordered],
            marker_color="#00d4ff",
            name="Reconstruction gap",
        )
    )
    fig.update_layout(height=300, margin={"l": 0, "r": 0, "t": 0, "b": 0}, title="Field Drift")
    return fig


def render_rows(rows: list[DashboardRow]) -> None:
    if not rows:
        st.info(
            "No stable RealityCompiler runs found. Run the compiler through the Python API, VS Code extension, or state-backed bridge."
        )
        return

    latest = rows[0]
    m_col1, m_col2, m_col3 = st.columns(3)
    m_col1.metric("Latest Run", latest.run_id)
    m_col2.metric("Status", latest.status)
    m_col3.metric("Confidence", f"{latest.confidence:.3f}")

    st.metric(
        "Lagrangian $L_D$",
        f"{latest.result.lagrangian_l_d:.4f}",
        delta=round(latest.result.lagrangian_l_d - rows[1].result.lagrangian_l_d, 4)
        if len(rows) > 1
        else 0,
    )
    st.metric("Reconstruction Gap", f"{latest.result.reconstruction_gap:.4f}")

    st.divider()

    c1, c2 = st.columns([1, 1])
    with c1:
        st.subheader("Latest Summary")
        st.write(latest.summary)
        st.info(f"**Next Action:** {latest.result.recommended_next_action}")
        st.json(latest.request)
    with c2:
        st.subheader("Latest Trajectory")
        st.write(latest.result.dashboard_card)
        st.plotly_chart(build_signature_figure(latest), use_container_width=True)

    st.divider()
    t1, t2 = st.columns(2)
    with t1:
        st.plotly_chart(build_lagrangian_figure(rows), use_container_width=True)
    with t2:
        st.plotly_chart(build_drift_figure(rows), use_container_width=True)

    with st.expander("Latest trace"):
        st.json(
            latest.result.raw_result.get("Trace", [])
            if isinstance(latest.result.raw_result, dict)
            else []
        )


def main() -> None:
    st.set_page_config(page_title="RealityCompiler Dashboard", layout="wide")
    st.title("🌀 RealityCompiler State Dashboard")
    st.markdown("Stable contract view over compiled runs, metrics, and trace-ready state.")

    base_dir = Path(__file__).resolve().parent
    state_path = Path(
        st.sidebar.text_input("SQLite state path", str(base_dir / "reality_state.db"))
    )
    legacy_path = Path(
        st.sidebar.text_input("Legacy JSON state path", str(base_dir / "qrft_mcp_state.json"))
    )

    rows = load_sqlite_rows(state_path)
    legacy_rows = load_legacy_rows(legacy_path)

    st.sidebar.metric("Stable runs", len(rows))
    st.sidebar.metric("Legacy turns", len(legacy_rows))

    render_rows(rows)

    if legacy_rows:
        with st.expander("Legacy QRFT state"):
            st.json(legacy_rows[-3:])


if __name__ == "__main__":
    main()
