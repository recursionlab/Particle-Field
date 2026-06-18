# OBSERVATION_INDEX.md
**Category**: Empirical & Forward (42)  
**Prefix**: `OBSERVATION_`  
**Last Updated**: June 2026  

---

## Files

| File | Observation | Description |
|------|-------------|-------------|
| `reality_compiler/operators/vitality.py` | System vitality | CPU, spectral health, phase |
| `reality_compiler/monitoring/adjoint.py` | Adjoint monitoring | Reconstruction gap, spectral gap |
| `reality_compiler/glitchon/detector.py` | Glitchon detection | Bayesian Surprise, Z2, HEP |

---

## Observational Data

| Observation | File | Source |
|-------------|------|--------|
| **CPU Load** | `operators/vitality.py` | `psutil.cpu_percent()` |
| **Spectral Health** | `monitoring/adjoint.py` | Spectral gap analysis |
| **Glitchon | `glitchon/detector.py` | Semantic markers, Z2, Bayesian |
| **Bayesian Surprise** | `glitchon/detector.py` | KL-divergence |

---

## Cross-References
- [VITALITY_INDEX.md](./VITALITY_INDEX.md) - Vitality monitoring
- [ADJOINT_INDEX.md](./ADJOINT_INDEX.md) - Adjoint monitoring
- [GLITCHON_INDEX.md](./GLITCHON_INDEX.md) - Glitchon detection