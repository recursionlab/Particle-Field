# KERNEL_INDEX.md
**Category**: Cross-reference (Internal)  
**Prefix**: `KERNEL_`  
**Last Updated**: June 2026  

---

## Files

| File | Kernel | Description |
|------|--------|-------------|
| `reality_compiler/operators/kernel.py` | Algebraic Kernel | Hopf, G2, Birkhoff, Radon, Adjoint |
| `reality_compiler/kernel/kernel.py` | Core Kernel | Hopf, G2, Braid, Birkhoff, Radon, Adjoint |

---

## Kernel Components

| Component | File | Description |
|-----------|------|-------------|
| **Hopf Algebra** | `operators/kernel.py` | Coproduct, antipode, G2 |
| **G2 Braid Stabilizer** | `operators/kernel.py` | dim=7 trace-free |
| **Birkhoff Factorization** | `operators/kernel.py` | Analytic/polar |
| **Radon Transform** | `operators/kernel.py` | Hecke eigensheaf |
| **Adjoint Functors** | `operators/kernel.py` | Reconstruction gap |

---

## Cross-References
- [ALGEBRA_INDEX.md](./ALGEBRA_INDEX.md) - Algebraic structures
- [TOPOLOGY_INDEX.md](./TOPOLOGY_INDEX.md) - Topological operators
- [ADJOINT_INDEX.md](./ADJOINT_INDEX.md) - Adjoint functors