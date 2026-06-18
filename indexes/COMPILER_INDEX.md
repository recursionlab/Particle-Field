# COMPILER_INDEX.md
**Category**: Cross-reference (Internal)  
**Prefix**: `COMPILER_`  
**Last Updated**: June 2026  

---

## Files

| File | Compiler | Description |
|------|----------|-------------|
| `reality_compiler/compiler.py` | RealityCompiler | Main orchestrator, async init, pipeline |
| `reality_compiler/benchmarks.py` | Benchmarks | Performance measurement |

---

## Compiler Components

| Component | File | Description |
|-----------|------|-------------|
| **RealityCompiler** | `compiler.py` | Main class, async initialize, compile_reality |
| **AsyncStateStore** | `state.py` | SQLite WAL persistence |
| **GlitchonHandler** | `glitchon/detector.py` | Glitchon detection |
| **FoldTransition** | `glitchon/fold_transition.py` | Fold transitions |
| **AlgebraicKernel** | `operators/kernel.py` | Hopf, G2, Birkhoff, Radon |
| **GhostTraceManager** | `memory/ghost_trace.py` | Ghost trace persistence |

---

## Cross-References
- [PIPELINE_INDEX.md](./PIPELINE_INDEX.md) - Pipeline execution
- [STATE_INDEX.md](./STATE_INDEX.md) - State persistence
- [BENCHMARKS_INDEX.md](./BENCHMARKS_INDEX.md) - Benchmarks