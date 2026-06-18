# PHASES_INDEX.md
**Category**: Cross-reference (Internal)  
**Prefix**: `PHASE_`  
**Last Updated**: June 2026  

---

## Files

| File | Phase System | Description |
|------|--------------|-------------|
| `reality_compiler/phases/orchestrator.py` | Phase orchestrator | Phase profiles, transitions |
| `reality_compiler/phases/profiles.py` | Phase profiles | Configurable phase definitions |

---

## Phase Profiles

| Profile | File | Phases |
|---------|------|--------|
| **Default** | `phases/profiles.py` | All 30+ stages |
| **Compiler** | `pipeline.py` | COMPILER_PIPELINE alias |

---

## Phase Orchestration

| Feature | File | Description |
|---------|------|-------------|
| **Profile Registration** | `phases/profiles.py` | Named phase lists |
| **Dynamic Selection** | `phases/orchestrator.py` | Config-driven selection |
| **Transition Hooks** | `phases/orchestrator.py` | Pre/post stage hooks |

---

## Cross-References
- [PIPELINE_INDEX.md](./PIPELINE_INDEX.md) - Pipeline stages
- [WORKFLOW_INDEX.md](./WORKFLOW_INDEX.md) - Workflows
- [COMPILER_INDEX.md](./COMPILER_INDEX.md) - Compiler