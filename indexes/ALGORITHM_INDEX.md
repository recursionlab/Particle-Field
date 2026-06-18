# ALGORITHM_INDEX.md
**Category**: Process & System (18)  
**Prefix**: `ALGORITHM_`  
**Last Updated**: June 2026  

---

## Files

| File | Algorithm | Description |
|------|-----------|-------------|
| `reality_compiler/pipeline.py` | Pipeline execution | Async stage execution, event emission |
| `reality_compiler/compiler.py` | Compiler orchestration | Async init, pipeline, state updates |
| `reality_compiler/operators/kernel.py` | Algebraic kernel | Hopf, G2, Birkhoff, Radon, Adjoint |
| `reality_compiler/operators/governor.py` | Deformed Euler | Meta-parameter recurrence |
| `reality_compiler/operators/adjoint.py` | Adjoint monitoring | Reconstruction gap, spectral gap |
| `reality_compiler/operators/vitality.py` | Vitality monitoring | J-H controllability, phase |
| `reality_compiler/operators/algebra.py` | Operator registry | Auto-registration, discovery |

---

## Algorithms Implemented

| Algorithm | File | Complexity | Purpose |
|-----------|------|------------|---------|
| **Pipeline Execution** | `pipeline.py` | O(n stages) | Async stage execution, event emission |
| **Compiler Orchestration** | `compiler.py` | O(pipeline) | Async init, pipeline, state management |
| **Hopf Algebra** | `operators/kernel.py` | O(dim³) | Coproduct, antipode, G2 |
| **Birkhoff Factorization** | `operators/kernel.py` | O(n³) | Analytic/polar decomposition |
| **G2 Braid Stabilizer** | `operators/kernel.py` | O(7³) | Trace-free projection |
| **Radon Transform** | `operators/kernel.py` | O(n·dim) | Hecke eigensheaf projection |
| **Adjoint Monitoring** | `operators/adjoint.py` | O(n²) | Reconstruction gap, spectral gap |
| **J-H Controllability** | `operators/vitality.py` | O(n²) | Modal vs Average controllability |
| **Deformed Euler** | `operators/governor.py` | O(1) | Meta-parameter recurrence |

---

## Cross-References
- [PIPELINE_INDEX.md](./PIPELINE_INDEX.md) - Pipeline stages
- [KERNEL_INDEX.md](./KERNEL_INDEX.md) - Algebraic kernel
- [GOVERNOR_INDEX.md](./GOVERNOR_INDEX.md) - Governor