# PROCESS_INDEX.md
**Category**: Process & System (20)  
**Prefix**: `PROCESS_`  
**Last Updated**: June 2026  

---

## Files

| File | Process | Description |
|------|---------|-------------|
| `reality_compiler/phases/orchestrator.py` | Phase orchestration | Phase profiles, transitions, evaluation |
| `reality_compiler/compiler.py` | Compilation process | Initialize → Pipeline → Update → Persist |
| `reality_compiler/phases/profiles.py` | Phase profiles | Configurable phase definitions |
| `reality_compiler/operators/governor.py` | Governor process | Deformed Euler recurrence |
| `reality_compiler/operators/vitality.py` | Vitality process | J-H monitoring, phase detection |

---

## Processes Defined

| Process | File | Description |
|---------|------|-------------|
| **Phase Orchestration** | `phases/orchestrator.py` | Profile-based phase selection, transitions |
| **Compilation** | `compiler.py` | Initialize → Pipeline → State update → Persist |
| **Digestive Cycle** | `compiler.py` | Satiety check → contract if full |
| **Governor Recurrence** | `operators/governor.py` | Deformed Euler meta-parameter evolution |
| **Vitality Monitoring** | `operators/vitality.py` | J-H controllability, phase detection |

---

## Cross-References
- [PHASES_INDEX.md](./PHASES_INDEX.md) - Phase orchestration
- [COMPILER_INDEX.md](./COMPILER_INDEX.md) - Compiler process
- [GOVERNOR_INDEX.md](./GOVERNOR_INDEX.md) - Governor process