# RealityCompiler Dashboard Guide

The dashboard in `dashboard_qrft.py` provides a lightweight UI for inspecting RealityCompiler runs.

## Run the Dashboard

From the repository root:

```bash
streamlit run dashboard_qrft.py
```

If Streamlit is not installed in the active environment:

```bash
.venv\Scripts\python.exe -m pip install streamlit
```

## State Sources

The dashboard reads two kinds of state:

1. **SQLite runs** from `reality_state.db` or a configured state path.
2. **Legacy JSON state** when SQLite data is unavailable.

SQLite is preferred because it preserves stable `CompileRequest` and `CompileResult` payloads.

## What You Can Inspect

The dashboard summarizes:

- Run ID and timestamp.
- Summary and recommended next action.
- Confidence score.
- Reconstruction gap.
- Semantic curvature.
- Birkhoff convergence ratio.
- FEP+ routing target and alignment scores.
- Still Whirl AIRSS score.
- Trace and metric counts.

## Operational Notes

- Use `realityCompiler.statePath` in the VS Code extension to write runs to a shared SQLite file.
- Use `SQLiteStateStore.reset()` only when intentionally clearing local state.
- Trace exports can be generated separately with `reality_compiler.trace_export`.
