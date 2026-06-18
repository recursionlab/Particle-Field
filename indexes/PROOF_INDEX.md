# PROOF_INDEX.md
**Category**: Core Logical (7)  
**Prefix**: `PROOF_`  
**Last Updated**: June 2026  

---

## Detailed Proofs

| File | Proof | Theorem |
|------|-------|---------|
| `reality_compiler/checks/associator_maslov.py` | Associator norm bound proof | Logic Tax Theorem |
| `reality_compiler/checks/associator_maslov.py` | 8th Cut Maslov reconciliation | 8th Cut Theorem |
| `reality_compiler/checks/bianchi.py` | Bianchi defect → Z120 stabilizer | Bianchi Identity |
| `reality_compiler/field/test_hopf_axioms.py` | Hopf algebra axioms | Hopf Algebra Theorem |
| `reality_compiler/field/test_hopf_axioms.py` | Antipode axiom | Antipode Lemma |
| `reality_compiler/field/test_hopf_axioms.py` | Coproduct coassociativity | Coproduct Lemma |
| `reality_compiler/operators/algebra.py` | Antipode existence | Antipode Lemma |
| `reality_compiler/operators/algebra.py` | Coproduct coassociativity | Coproduct Lemma |

---

## Proof Structures

| Proof | Method | File |
|-------|--------|------|
| Associator Norm Bound | Algebraic manipulation + norm bound | `checks/associator_maslov.py` |
| 8th Cut Reconciliation | Maslov Index (7/8) multiplication | `checks/associator_maslov.py` |
| Bianchi Defect → Z120 | De Rham cohomology + Grothendieck Topos | `checks/bianchi.py` |
| Hopf Antipode | `S(L) = -L` with negation kernel | `field/test_hopf_axioms.py` |
| Coproduct Coassociativity | `(Δ⊗id)Δ = (id⊗Δ)Δ` | `field/test_hopf_axioms.py` |
| Antipode Existence | `S(L) = -L` with negation kernel | `operators/algebra.py` |

---

## Cross-References
- [THEOREM_INDEX.md](./THEOREM_INDEX.md) - Parent theorems
- [LEMMA_INDEX.md](./LEMMA_INDEX.md) - Supporting lemmas
- [CHECKS_INDEX.md](./CHECKS_INDEX.md) - Implementation checks