# DEFINITION_INDEX.md
**Category**: Core Logical (4)  
**Prefix**: `DEFINITION_`  
**Last Updated**: June 2026  

---

## Files

| File | Description | Key Definitions |
|------|-------------|-----------------|
| `reality_compiler/types.py` | Core type aliases | `FieldArray`, `JSONValue`, `JSONDict`, `WordSense`, `MScript`, `RealityAxis` |
| `reality_compiler/torsion.py` | Torsion tensor definition | `TorsionTensor` (Hermitian matrix, dimension, magnitude, spectral_radius) |
| `reality_compiler/field/torsion.py` | Field torsion module | `TorsionTensor` with spectral methods |
| `reality_compiler/torsion.py` (root) | Root torsion types | `TorsionTensor` with matrix operations |

---

## Core Type Definitions

| Type | File | Description |
|------|------|-------------|
| `FieldArray` | `types.py` | `npt.NDArray[np.float64]` - semantic field arrays |
| `JSONValue` | `types.py` | `str \| int \| float \| bool \| None \| dict \| list` |
| `JSONDict` | `types.py` | `dict[str, Any]` |
| `WordSense` | `types.py` | Token + operator_label + functional_logic + semantic_weight |
| `MScript` | `types.py` | Polypeptide sequence of WordSense objects |
| `RealityAxis` | `types.py` | obj_subj, priv_pub, var_inv, pres_ext (FEP+ coordinates) |
| `TorsionTensor` | `torsion.py` | Hermitian matrix with dimension, magnitude, spectral_radius |

---

## Cross-References
- [TYPES_INDEX.md](./TYPES_INDEX.md) - Complete type catalog
- [AXIOM_INDEX.md](./AXIOM_INDEX.md) - Foundational axioms
- [ONTOLOGY_INDEX.md](./ONTOLOGY_INDEX.md) - Ontological structures