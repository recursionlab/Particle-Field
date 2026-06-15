# RealityCompiler User Guide

This guide explains how to use the hardened RealityCompiler package without reading the implementation.

## 1. What RealityCompiler Does

RealityCompiler turns a symbolic intent, question, contradiction, or prompt into a structured semantic compilation result. It is designed for recursive meaning work, QRFT/MRCOS workflows, and traceable experimentation.

The current package focuses on:

- Stable input and output contracts.
- SQLite-backed state persistence.
- Structured event tracing.
- Dashboards and editor integrations.
- Optional algebra plugin extension points.
- Quality checks for semantic field consistency.

## 2. Core Concepts

### Compile Request

A compile request is the stable boundary for submitting work. It contains:

- `input_signal`: the text, question, contradiction, or intent to compile.
- `is_rerun`: whether the run follows a glitchon fold transition.
- `reseed_payload`: optional ghost-trace residue for reseeding.
- `pipeline_name`: currently defaults to `compiler`.

### Compile Result

A compile result is the stable product contract. It includes:

- Plain-language summary fields.
- Evidence and recommended next action.
- Structured metrics and semantic photons.
- FEP+ reality-axis routing fields.
- Aeonic refraction and Still Whirl AIRSS reports.
- Raw symbolic result data for advanced users.

## 3. Running the Compiler in Python

```python
from reality_compiler.compiler import RealityCompiler

compiler = RealityCompiler()
result = compiler.compile_reality("fold paradox unity gap")

print(result["Summary"])
print(result["Reality_Axis"])
print(result["Still_Whirl_AIRSS"])
```

The compiler validates empty or invalid input before running the pipeline and raises `ValueError` for invalid input.

## 4. Using SQLite State

RealityCompiler can persist anchors, ghost traces, runs, and metrics into SQLite.

```python
from reality_compiler.state import SQLiteStateStore

store = SQLiteStateStore("reality_state.db")
try:
    store.save_anchor("anchor-1", {"label": "stability"})
    anchor = store.get_anchor("anchor-1")
finally:
    store.close()
```

Use `store.reset()` only when intentionally clearing local state. The state schema is versioned, and incompatible schemas raise an explicit migration/reset error.

## 5. Exporting Traces

Events emitted during compilation can be exported for debugging or dashboards.

```python
from reality_compiler.trace_export import export_trace_jsonl

count = export_trace_jsonl("trace.jsonl")
print(f"Exported {count} events")
```

Use `pipeline_run_id` or `event_type` to filter trace output.

## 6. Dashboard

Run the Streamlit dashboard to inspect stored runs:

```bash
streamlit run dashboard_qrft.py
```

The dashboard reads:

1. SQLite runs from the selected state database.
2. Legacy JSON state files when SQLite data is unavailable.

## 7. VS Code Extension

The extension adds editor commands:

- `RealityCompiler: Compile Selection`
- `RealityCompiler: Show Last Result`
- `RealityCompiler: Reset State`

Settings:

- `realityCompiler.pythonPath`: optional Python executable path.
- `realityCompiler.statePath`: optional SQLite state path.

The extension calls `extension/bridge.py`, which validates the request through `CompileRequest` and returns a JSON-safe `CompileResult`.

## 8. Algebra Plugins

Algebra plugins are optional. The core compiler remains self-contained.

A plugin must implement:

```python
class AlgebraPlugin(Protocol):
    name: str

    def transform(self, matrix: NDArray[np.float64]) -> NDArray[np.float64]:
        ...

    def invariants(self, matrix: NDArray[np.float64]) -> dict[str, float]:
        ...
```

Register plugins with `AlgebraPluginRegistry`. The default registry contains the safe identity plugin.

## 9. Quality Checks

The hardened package includes checks for:

- Associator norm drift.
- Maslov gap bounds.
- Bianchi torsion defect monitoring.
- Sedenion zero-divisor metrics.
- G2 braid stabilization.
- Hecke eigensheaf reporting.
- FEP+ axis routing.

These checks are intended to catch semantic-field instability before it becomes a silent failure.

## 10. Recommended Workflow

1. Start with a clear contradiction or intent.
2. Compile it through `RealityCompiler.compile_reality`.
3. Inspect the stable result fields.
4. Export the trace if you need debugging evidence.
5. Review the dashboard for longitudinal state.
6. Treat raw symbolic fields as advanced diagnostics, not the primary user-facing output.
