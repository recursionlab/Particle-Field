# ADJOINT_INDEX.md
**Category**: Cross-reference (Internal)  
**Prefix**: `ADJOINT_`  
**Last Updated**: June 2026  

---

## Files

| File | Adjoint | Description |
|------|---------|-------------|
| `reality_compiler/operators/adjoint.py` | AdjointMonitor | Reconstruction gap, spectral gap |
| `reality_compiler/operators/adjoint.py` | SpectralGapMonitor | Spectral health analysis |
| `reality_compiler/adjoint.py` | AdjointMonitor | Reconstruction gap |

---

## Adjoint Components

| Component | File | Purpose |
|-----------|------|---------|
| **AdjointMonitor** | `operators/adjoint.py` | Reconstruction gap, spectral gap |
| **SpectralGapMonitor** | `operators/adjoint.py` | Spectral health analysis |
| **Reconstruction Gap** | `operators/adjoint.py` | `||id - f*∘f_*||` |

---

## Cross-References
- [KERNEL_INDEX.md](./KERNEL_INDEX.md) - Algebraic kernel
- [MONITORS_INDEX.md](./MONITORS_INDEX.md) - Monitoring systems
- [INVARIANT_INDEX.md](./INVARIANT_INDEX.md) - Conserved quantities