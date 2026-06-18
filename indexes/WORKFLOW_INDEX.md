# WORKFLOW_INDEX.md
**Category**: Process & System (19)  
**Prefix**: `WORKFLOW_`  
**Last Updated**: June 2026  

---

## Files

| File | Workflow | Description |
|------|----------|-------------|
| `reality_compiler/pipeline.py` | Pipeline execution | Modular stages, async execution, event emission |
| `reality_compiler/phases/orchestrator.py` | Phase orchestration | Phase profiles, transitions |
| `reality_compiler/compiler.py` | Compile workflow | Init → Pipeline → State update → Persist |
| `reality_compiler/phases/profiles.py` | Phase profiles | Configurable phase definitions |

---

## Workflows Defined

| Workflow | File | Stages |
|---------|------|--------|
| **Default Pipeline** | `pipeline.py` | 30+ stages: Validate → Ground → Prion → SCULPT → Determinacy → Reseed → Meta-priors → Allocative → Distinction → Holographic → Resonance → Shadow → Chiral → Directed Laplacian → Möbius → Missing Field → Grothendieck → DeRham → Grounding → Omega Sync → Sovereign Governor → Sedenion Analysis → Bott Periodicity → Lagrangian → Curvature Evolution → Yoneda → Yoneda → Morse → Symplectic → Quantum Tunneling → Ricci Flow → Exceptional Point → Adjust → Glitchon → Holon → Autopoietic → Memory Anchor → Crystallization → Emergence → Torsion Saturation → Aeonic Refraction → Result Assembly → Integrity Audit → Topological Correction → Serialization |
| **Compiler Pipeline** | `compiler.py` | Same + Glitchon detection → Fold Transition → Rerun |
| **Phase Orchestration** | `phases/orchestrator.py` | Profile-based phase selection |

---

## Cross-References
- [PIPELINE_INDEX.md](./PIPELINE_INDEX.md) - Pipeline stages
- [PHASES_INDEX.md](./PHASES_INDEX.md) - Phase orchestration
- [COMPILER_INDEX.md](./COMPILER_INDEX.md) - Compiler workflow