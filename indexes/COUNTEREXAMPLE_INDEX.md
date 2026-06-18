# COUNTEREXAMPLE_INDEX.md
**Category**: Core Logical (8)  
**Prefix**: `COUNTEREXAMPLE_`  
**Last Updated**: June 2026  

---

## Counterexamples & Edge Cases

| File | Counterexample | Purpose |
|------|----------------|---------|
| `reality_compiler/field/test_hopf_axioms.py` | Non-associative operators | Test associator norm |
| `reality_compiler/field/test_hopf_axioms.py` | Non-commutative operators | Test commutator |
| `reality_compiler/operators/algebra.py` | Non-Hermitian matrices | Test Hermiticity preservation |
| `reality_compiler/operators/algebra.py` | Non-associative algebras | Test associator norm |
| `reality_compiler/operators/collapse.py` | Anti-idempotent negation | Test ¬(¬x) ≠ x |

---

## Key Counterexamples

| Counterexample | File | Demonstrates |
|----------------|------|--------------|
| `A(B(C(x))) ≠ A(B(C(x)))` | `field/test_hopf_axioms.py` | Associator drift |
| `AB ≠ BA` | `field/test_hopf_axioms.py` | Non-commutativity |
| `T ≠ T†` | `operators/algebra.py` | Hermiticity violation |
| `¬(¬x) ≠ x` | `operators/collapse.py` | Anti-idempotent negation |
| `∇×𝓘 ≠ 0` | `operators/collapse.py` | Torsion field non-zero |

---

## Cross-References
- [LEMMA_INDEX.md](./LEMMA_INDEX.md) - Lemmas they test
- [PROOF_INDEX.md](./PROOF_INDEX.md) - Proofs they validate
- [TEST_INDEX.md](./TEST_INDEX.md) - Test implementations