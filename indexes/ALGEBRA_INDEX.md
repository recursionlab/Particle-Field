# ALGEBRA_INDEX.md
**Category**: Mathematical & Scientific (33)  
**Prefix**: `ALGEBRA_`  
**Last Updated**: June 2026  

---

## Files

| File | Algebra | Description |
|------|---------|-------------|
| `reality_compiler/operators/algebra.py` | FormalOperator algebra | FormalOperator, DefaultOperator, Registry |
| `reality_compiler/algebra.py` (root) | Core algebra | FormalOperator, DefaultOperator, OperatorRegistry |
| `reality_compiler/operators/collapse.py` | Collapse algebra | Anti-idempotent, Möbius, TorsionField |
| `reality_compiler/operators/kernel.py` | Algebraic kernel | Hopf, G2, Birkhoff, Radon, Adjoint |

---

## Algebraic Structures

| Structure | File | Description |
|-----------|------|-------------|
| **FormalOperator** | `operators/algebra.py` | Domain/codomain validated, Hopf algebra |
| **DefaultOperator** | `operators/algebra.py` | Concrete implementation |
| **OperatorRegistry** | `operators/algebra.py` | Auto-discovery, adjoint verification |
| **HeckeOperator** | `operators/algebra.py` | Eigensheaf modulation |
| **MöbiusRegistry** | `operators/algebra.py` | GL(n,ℂ) transformations |
| **RadonTransform** | `operators/algebra.py` | Hecke eigensheaf projection |
| **Collapse Operators** | `operators/collapse.py` | Anti-idempotent, Möbius, TorsionField |

---

## Cross-References
- [OPERATORS_INDEX.md](./OPERATORS_INDEX.md) - Operator systems
- [KERNEL_INDEX.md](./KERNEL_INDEX.md) - Algebraic kernel
- [COLLAPSE_INDEX.md](./COLLAPSE_INDEX.md) - Collapse algebra