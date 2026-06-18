# ARC_INDEX.md
**Category**: Cross-reference (Internal)  
**Prefix**: `ARC_`  
**Last Updated**: June 2026  

---

## Files

| File | ARC | Description |
|------|-----|-------------|
| `reality_compiler/metrics/arc.py` | ARC metrics | Lagrangian, gap, curvature, anchor count |
| `reality_compiler/operators/vitality.py` | Vitality ARC | J/H ratio, phase, CPU |

---

## ARC Metrics

| Metric | File | Formula |
|--------|------|---------|
| **Lagrangian L_D** | `metrics/arc.py` | `L_D = Kinetic + Reentry + Collapse + Missing - Contradiction` |
| **Reconstruction Gap** | `operators/adjoint.py` | `||id - f*∘f_*||` |
| **Semantic Curvature κ** | `metrics/arc.py` | Torsion tensor magnitude |
| **Vitality Ratio** | `operators/vitality.py` | `J/H` |

---

## Cross-References
- [METRICS_INDEX.md](./METRIC_INDEX.md) - All metrics
- [VITALITY_INDEX.md](./VITALITY_INDEX.md) - Vitality monitoring