# INVARIANT_INDEX.md
**Category**: Core Logical (10)  
**Prefix**: `INVARIANT_`  
**Last Updated**: June 2026  

---

## Files

| File | Invariant | Purpose |
|------|-----------|---------|
| `reality_compiler/adjoint.py` | Adjoint convergence | Monitor f* ∘ f_* → id |
| `reality_compiler/operators/adjoint.py` | Adjoint convergence | Monitor reconstruction gap |
| `reality_compiler/monitoring/adjoint.py` | Adjoint convergence | Spectral gap monitoring |
| `reality_compiler/operators/vitality.py` | Vitality ratio J/H | Edge of Chaos detection |
| `reality_compiler/operators/adjoint.py` | Spectral gap | Spectral health monitoring |
| `reality_compiler/operators/kernel.py` | Systemic satiety | Digestive cycle trigger |

---

## Conserved Quantities

| Invariant | File | Conservation Law |
|-----------|------|------------------|
| **Adjoint Convergence** | `adjoint.py` | `||id - f*∘f_*|| → 0` |
| **Spectral Gap** | `adjoint.py` | `gap > threshold` → stability |
| **Vitality Ratio** | `vitality.py` | `J/H ≈ 1` = Edge of Chaos |
| **Systemic Satiety** | `kernel.py` | `satiety = 1 - (torsion/coherence)` |
| **Symplectic Energy** | `operators/topological.py` | `H = ½p² + V(q)` conserved |
| **Information (Landauer)** | `operators/topological.py` | Erasure → Torsion Spine |

---

## Cross-References
- [THEOREM_INDEX.md](./THEOREM_INDEX.md) - Parent theorems
- [ADJOINT_INDEX.md](./ADJOINT_INDEX.md) - Adjoint operators
- [VITALITY_INDEX.md](./VITALITY_INDEX.md) - Vitality monitoring