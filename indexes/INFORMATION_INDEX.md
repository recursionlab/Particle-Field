# INFORMATION_INDEX.md
**Category**: Mathematical & Scientific (37)  
**Prefix**: `INFORMATION_`  
**Last Updated**: June 2026  

---

## Files

| File | Information | Description |
|------|-------------|-------------|
| `reality_compiler/operators/adjoint.py` | Information conservation | Reconstruction gap, spectral gap |
| `reality_compiler/operators/topological.py` | Symplectic conservation | Hamiltonian energy H = ½p² + V(q) |
| `reality_compiler/operators/kernel.py` | Information flow | Hopf algebra, Landauer compliance |

---

## Information-Theoretic Concepts

| Concept | File | Description |
|---------|------|-------------|
| **Reconstruction Gap** | `operators/adjoint.py` | `||id - f*∘f_*||` - meaning loss |
| **Spectral Gap** | `operators/adjoint.py` | Eigenvalue gap → stability |
| **Landauer Compliance** | `operators/topological.py` | Erasure → Torsion Spine |
| **Symplectic Energy** | `operators/topological.py` | H = ½p² + V(q) conserved |

---

## Cross-References
- [ADJOINT_INDEX.md](./ADJOINT_INDEX.md) - Adjoint operators
- [TOPOLOGY_INDEX.md](./TOPOLOGY_INDEX.md) - Topological conservation
- [KERNEL_INDEX.md](./KERNEL_INDEX.md) - Algebraic kernel