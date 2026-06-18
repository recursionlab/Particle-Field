# LEMMA_INDEX.md
**Category**: Core Logical (5)  
**Prefix**: `LEMMA_`  
**Last Updated**: June 2026  

---

## Supporting Lemmas

| File | Lemma | Purpose |
|------|-------|---------|
| `reality_compiler/operators/algebra.py` | `associator` Lemma | `[A,B,C] = (A∘B)∘C - A∘(B∘C)` measures non-associative drift |
| `reality_compiler/operators/algebra.py` | `antipode` Lemma | `S(L) = -L` provides inverse for algebraic closure |
| `reality_compiler/operators/algebra.py` | `coproduct` Lemma | `Δ(L) = L⊗I + I⊗L` for non-destructive synthesis |
| `reality_compiler/operators/algebra.py` | `commutator` Lemma | `[A,B] = AB - BA` measures non-commutativity |
| `reality_compiler/operators/algebra.py` | `adjoint` Lemma | `f*` s.t. `⟨fU,V⟩ = ⟨U,f*V⟩` |
| `reality_compiler/operators/algebra.py` | `algebroid_check` Lemma | Weak C*-Hopf algebroid associator norm |
| `reality_compiler/field/projector.py` | Holographic Reduction Lemma | 3D Bulk → 1D Boundary via Ricci Flow |
| `reality_compiler/operators/topological.py` | Birkhoff Factorization Lemma | Decompose into analytic/polar parts |
| `reality_compiler/operators/topological.py` | G2 Braid Stabilizer Lemma | Trace-free invariants for G2 Lie algebra |

---

## Key Lemma Statements

| Lemma | Statement | File |
|-------|-----------|------|
| Associator Norm | `||[A,B,C]|| ≤ logic_tax (137)` | `operators/algebra.py` |
| Antipode Existence | `∀L: S(L) = -L` exists | `operators/algebra.py` |
| Coproduct Coassociativity | `(Δ⊗id)Δ = (id⊗Δ)Δ` | `operators/algebra.py` |
| Birkhoff Decomposition | `T = A₊ · A₋⁻¹` with `A₊` analytic, `A₋` polar | `operators/topological.py` |
| G2 Stabilization | `tr(stabilized(T)) = 0` for G2(7) | `operators/topological.py` |

---

## Cross-References
- [THEOREM_INDEX.md](./THEOREM_INDEX.md) - Proven theorems
- [ALGEBRA_INDEX.md](./ALGEBRA_INDEX.md) - Algebraic structures
- [TOPOLOGY_INDEX.md](./TOPOLOGY_INDEX.md) - Topological structures