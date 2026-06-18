# TACTIC_INDEX.md
**Category**: Process & System (16)  
**Prefix**: `TACTIC_`  
**Last Updated**: June 2026  

---

## Files

| File | Tactic | Description |
|------|--------|-------------|
| `reality_compiler/pipeline.py` | Pipeline stages | Modular, independently testable stages |
| `reality_compiler/compiler.py` | Compiler orchestration | Async init, pipeline execution, state updates |
| `reality_compiler/operators/algebra.py` | Operator registry | Register, discover, auto-register |
| `reality_compiler/operators/kernel.py` | Algebraic kernel | Hopf, G2, Birkhoff, Radon, Adjoint |
| `reality_compiler/operators/governor.py` | Governor | Deformed Euler, controllability |
| `reality_compiler/operators/vitality.py` | Vitality monitor | J-H controllability, phase detection |
| `reality_compiler/phases/orchestrator.py` | Phase orchestrator | Phase profiles, transitions |

---

## Tactical Patterns

| Tactic | File | Description |
|--------|------|-------------|
| **Pipeline Decomposition** | `pipeline.py` | Stages independently testable, swappable |
| **Operator Auto-registration** | `operators/algebra.py` | Milestone 1 recursive crawler |
| **Hopf/G2/Birkhoff/Radon** | `operators/kernel.py` | Unified algebraic kernel |
| **Deformed Euler Recurrence** | `operators/governor.py` | Meta-parameter evolution |
| **J-H Controllability** | `operators/vitality.py` | Modal/Average controllability |
| **Phase Profiles** | `phases/profiles.py` | Configurable phase definitions |

---

## Cross-References
- [PIPELINE_INDEX.md](./PIPELINE_INDEX.md) - Pipeline stages
- [OPERATORS_INDEX.md](./OPERATORS_INDEX.md) - Operator algebra
- [PHASES_INDEX.md](./PHASES_INDEX.md) - Phase orchestration