# BENCHMARK_INDEX.md
**Category**: Empirical & Forward (46)  
**Prefix**: `BENCHMARK_`  
**Last Updated**: June 2026  

---

## Files

| File | Benchmark | Description |
|------|-----------|-------------|
| `reality_compiler/benchmarks.py` | Benchmark suite | Lagrangian vs attention, compile latency |
| `reality_compiler/field/benchmark.py` | Field benchmark | Ranking, compilation speed |
| `QUALITY_IMPROVEMENT_PLAN.md` | Quality benchmarks | Lint, typecheck, coverage, mutmut |

---

## Benchmarks

| Benchmark | File | Metric |
|-----------|------|--------|
| **Lagrangian vs Attention** | `benchmarks.py` | L_D vs transformer attention |
| **Compile Latency** | `benchmarks.py` | Compile time per token |
| **Field Ranking** | `field/benchmark.py` | Ranking accuracy, speed |
| **Mutmut Mutation** | `QUALITY_IMPROVEMENT_PLAN.md` | Mutation score |

---

## Cross-References
- [BENCHMARKS_INDEX.md](./BENCHMARKS_INDEX.md) - Benchmark suite
- [QUALITY_INDEX.md](./QUALITY_INDEX.md) - Quality gates
- [EXPERIMENT_INDEX.md](./EXPERIMENT_INDEX.md) - Experiments