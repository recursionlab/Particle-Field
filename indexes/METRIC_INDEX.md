# METRIC_INDEX.md
**Category**: Empirical & Forward (45)  
**Prefix**: `METRIC_`  
**Last Updated**: June 2026  

---

## Files

| File | Metric | Description |
|------|--------|-------------|
| `reality_compiler/metrics/arc.py` | ARC metrics | Lagrangian, gap, curvature, anchor count |
| `reality_compiler/operators/vitality.py` | Vitality metrics | J/H ratio, phase, CPU, spectral |
| `reality_compiler/operators/adjoint.py` | Adjoint metrics | Reconstruction gap, spectral gap |

---

## Metrics Defined

| Metric | File | Formula / Source |
|--------|------|------------------|
| **Lagrangian L_D** | `metrics/arc.py` | Kinetic + Reentry + Collapse + Missing - Contradiction |
| **Reconstruction Gap** | `operators/adjoint.py` | `||id - f*∘f_*||` |
| **Semantic Curvature κ** | `metrics/arc.py` | Torsion tensor magnitude |
| **Vitality Ratio J/H** | `operators/vitality.py` | Modal / Average controllability |
| **Spectral Gap** | `operators/adjoint.py` | Eigenvalue gap |
| **CPU Load** | `operators/vitality.py` | `psutil.cpu_percent()` |
| **Birkhoff Convergence** | `metrics/arc.py` | Analytic/polar ratio |

---

## Cross-References
- [ARC_INDEX.md](./ARC_INDEX.md) - ARC metrics
- [VITALITY_INDEX.md](./VITALITY_INDEX.md) - Vitality metrics
- [ADJOINT_INDEX.md](./ADJOINT_INDEX.md) - Adjoint metrics