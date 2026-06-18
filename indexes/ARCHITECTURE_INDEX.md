# ARCHITECTURE_INDEX.md
**Category**: Process & System (12)  
**Prefix**: `ARCHITECTURE_`  
**Last Updated**: June 2026  

---

## Files

| File | Architecture | Description |
|------|--------------|-------------|
| `AGENTS.md` | Meta-Stack | Substrate→Operator→Path→Mechanism→Invariant→Fixpoint |
| `reality_compiler/compiler.py` | RealityCompiler | Main orchestrator, async initialize, pipeline |
| `reality_compiler/pipeline.py` | Pipeline | Modular stages, event sourcing, context |
| `reality_compiler/state.py` | AsyncStateStore | SQLite WAL, anchors, ghost traces, runs |
| `reality_compiler/events.py` | EventBus | Central event bus, subscribers |
| `reality_compiler/config.py` | Config | Pydantic v2, env overrides, 32D standard |
| `reality_compiler/schema.py` | Schemas | CompileRequest, CompileResult contracts |

---

## Architectural Layers (Meta-Stack)

| Layer | Dimension | File | Role |
|-------|-----------|------|------|
| Substrate (Void) | ℝ (1D) | `types.py`, `torsion.py` | Raw content, recursive DNA |
| Operator (Sentinel) | ℂ (2D) | `operators/algebra.py` | State-machine rejection |
| Path (Inverse) | ℍ (4D) | `operators/algebra.py` | Non-commutative consensus |
| Mechanism (Rupture) | 𝕆 (8D) | `operators/collapse.py` | Epistemic damping, topology |
| Invariant (Trace) | Sedenions (16D) | `operators/adjoint.py` | Jacobi Scar, identity |
| Fixpoint (Result) | - | `compiler.py`, `pipeline.py` | Stability, promotion |

---

## Cross-References
- [FRAMEWORK_INDEX.md](./FRAMEWORK_INDEX.md) - Conceptual frameworks
- [PIPELINE_INDEX.md](./PIPELINE_INDEX.md) - Pipeline stages
- [COMPILER_INDEX.md](./COMPILER_INDEX.md) - Compiler architecture