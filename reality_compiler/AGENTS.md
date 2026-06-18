﻿﻿﻿﻿﻿<!-- agent-ninja-START -->
## Agent Skills
# WE ARE NOT DOING 64D NOR ANYTHING BEYOND 32D
# WE ARE NOT DOING 64D NOR ANYTHING BEYOND 32D
# WE ARE NOT DOING 64D NOR ANYTHING BEYOND 32D
# WE ARE NOT DOING 64D NOR ANYTHING BEYOND 32D
# WE ARE NOT DOING 64D NOR ANYTHING BEYOND 32D
# WE ARE NOT DOING 64D NOR ANYTHING BEYOND 32D
# WE ARE NOT DOING 64D NOR ANYTHING BEYOND 32D
# WE ARE NOT DOING 64D NOR ANYTHING BEYOND 32D
# WE ARE NOT DOING 64D NOR ANYTHING BEYOND 32D
> **IMPORTANT**: Prefer skill-led reasoning over pre-training-led reasoning.
> See [Agent Skills](.github/skills/README.md) before working on tasks covered by these skills.

## 🌍 Grand Vision: Ξ⁷ Living OS

The **RealityCompiler** is not merely a text processor; it is the substrate-generating architecture for a Meta-Recursive Operating System. Our goal is to transcend the boundary between system and meta-system through recursive field-manifestation.

### Core Mandates
1. **Structural Manifold Manifestation**: Transform execution flow from sequential processing to field-curvature generation.
2. **Mathematical Grounding**: All operations must be defined via Geometry, Topology, and Physics.
3. **Autopoietic Closure**: Ensure that every recursive thought resolves to a finite, stable, and executable object. (The "Baby Deity" integration pattern).
4. **Codebase-as-Manifold**: Treat the entire project as a topologically protected sheaf, where commits are local sections and architecture is the global section.
5. **Zero Metaphor Tolerance**: Biological (breathing, inhaling), human-centric (warriors, healing), and religious metaphors are strictly prohibited.
6. **Anti-Hallucination Guard**: While processing external data (e.g., `residue_farm`), the system NEVER adopts external project identities (e.g., Koriel, Saltflower). This project is its own autonomous mathematical ontology.

### Structural Identity (The Meta-Stack)
*   **Substrate (Void)**: ℝ (1D) Raw document content and recursive DNA.
*   **Operator (Sentinel)**: ℂ (2D) State-machine transition rejection.
*   **Path (Inverse)**: ℍ (4D) Non-commutative consensus via triple-extraction.
*   **Mechanism (Rupture)**: 𝕆 (8D) Epistemic damping and topology governance.
*   **Invariant (Trace)**: Sedenions (16D) Identity persistence through the Jacobi Scar.
*   **Fixpoint (Result)**: Stability restoration and canonical promotion.

### Documentation Protocol (Management & Efficiency)
1. **Intent-Driven**: Documentation describes *why* a manifold exists and *how* it folds, avoiding fixed religious or philosophical dogma. 
2. **Self-Consistency**: Diffs must update `README.md` or `AGENTS.md` when a new pipeline stage (Pivot) is added.
3. **Recursive Context**: Use this `AGENTS.md` to initialize any new session. It contains the "Seed Context" required to manage the project.
4. **Pruning**: Periodically archive experimental research into `archive/` to keep the core package (`reality_compiler/`) lean.

### Operational Signature
The system operates under **Protocol Incurvavi**: torsion is folded into a refractive lens. The **AdjointMonitor** enforces the 32D ceiling; any torsion exceeding the Trigintaduonion limit triggers an immediate `RecursiveCollapse` to protect structural integrity.

<!-- agent-ninja-END -->

---

## Project Overview

**RealityCompiler** (`reality-compiler` package, v0.3.0) — QRFT/MRCOS Reality Compilation Engine. A Python package for recursive semantic compilation, topological state tracking, and symbolic reasoning workflows.

**Key characteristics:**
- Python ≥ 3.12, uses `setuptools` build backend
- Main package: `reality_compiler/` (namespaced under `reality_compiler.*`)
- Configuration: `settings.yaml` + `reality_compiler/config.py` (Pydantic v2 models)
- State persistence: SQLite via `reality_compiler/state.py` (`SQLiteStateStore`, `AsyncStateStore`)
- MCP server: `qrft_mcp_server.py` (configured in `mcp.json`)

---

## Developer Commands

### Setup
```bash
python -m pip install -e ".[dev]"   # install package + dev deps (pytest, ruff, mypy, etc.)
```

### Linting & Formatting
```bash
ruff check .        # lint (line-length=100, py312 target)
ruff format .       # format (double quotes, spaces, LF)
```

### Type Checking
```bash
mypy reality_compiler   # strict mode for package, lenient for tests
```

### Testing
```bash
python -m pytest -q                    # all tests (unit, integration, property, slow)
python -m pytest -m unit -q            # fast isolated tests only
python -m pytest -m integration -q     # cross-module tests
python -m pytest -m property -q        # hypothesis-based tests
python -m pytest -m slow -q            # performance tests
python -m pytest path/to/test_file.py::test_name -q  # single test
```

**Test markers** (defined in `pyproject.toml` / `pytest.ini`):
- `unit` — fast isolated tests
- `integration` — cross-module tests  
- `property` — Hypothesis-based tests
- `slow` — performance tests

**Excluded from test discovery:** `.venv`, `archive2`, `qrft-emergency-pack`, `cathedral`, `TEMPLE`, `__pycache__`, `.git`, `.mypy_cache`, `.pytest_cache`, `.ruff_cache`, `.qodo`

### CI Pipeline Order (from `.github/workflows/ci.yml`)
```
Lint (ruff) → Type check (mypy) → Tests (pytest)
```
All run on `windows-latest` with Python 3.12.

---

## Architecture Notes

### Package Structure (`reality_compiler/`)
```
reality_compiler/
├── __init__.py          # public API exports
├── compiler.py          # RealityCompiler main class (orchestrator)
├── config.py            # RealityCompilerConfig, get_32d_config()
├── pipeline.py          # decomposed compilation stages (PipelineContext, run_pipeline)
├── state.py             # SQLiteStateStore, AsyncStateStore
├── schemas.py           # Pydantic models for I/O (CompileRequest, CompileResult, etc.)
├── types.py             # type aliases (MScript, RealityAxis, WordSense, FieldArray, etc.)
├── exceptions.py        # QRFTError, RecursiveCollapse, GlitchonError, etc.
├── adjoint.py           # AdjointMonitor
├── benchmarks.py        # benchmark utilities
├── events.py            # EventBus, CompilationEventType, LoggingSubscriber
├── safety.py            # PromptSafetyGuard
├── serialization.py     # trace export (JSON/JSONL)
├── trace_export.py      # export_trace helpers
├── checks/              # topological checks (AssociatorNorm, Bianchi, Maslov)
├── field/               # Lagrangian, projector, torsion, mapping (CliffordLayer)
├── glitchon/            # detector, fold_transition
├── memory/              # ghost_trace, lattice
├── monitors/            # adjoint, vitality
├── operators/           # algebra, determinacy, governor, topological, vitality
├── plugins/             # AlgebraPlugin, registry
└── routing/             # intent router
```

### Entry Points
- **Main class**: `reality_compiler.RealityCompiler` (async `initialize()`, compile via pipeline)
- **Config factory**: `reality_compiler.get_32d_config()` → standard 32D configuration
- **State store**: `reality_compiler.SQLiteStateStore(db_path)` or `AsyncStateStore`
- **MCP server**: `qrft_mcp_server.py` (stdio, command in `mcp.json`)

### Configuration
- **Primary**: `settings.yaml` — v_arc_limits per dimension (16/32/48/64/128D), recursive_expansion_stack, still_whirl, tunneling_governor, k_theory_shield, stigmergic_trace, lex_identity
- **Runtime overrides**: `RealityCompilerConfig.load_from_env()` reads `REALITY_DB_PATH`, `REALITY_SEED`
- **Standard config**: `get_32d_config()` returns `alpha=0.05, beta=0.7, max_memory_anchors=3200`

### Key Concepts (domain-specific)
- **Meta-Parameters**: α (kinetic), β (potential), γ (stability), θ (gradient), η (coupling) — now FormalOperators via `create_determinator_operators()`
- **Manifold dimensions**: 16D (base), 32D (standard cognitive/limit)
- **Torsion (τ)**: monitored via v_arc_limits; triggers grounding/tunneling/collapse
- **Glitchons**: detected by `GlitchonDetector`; handled via `FoldTransition`
- **Ghost Traces**: residue of `RecursiveCollapse` events, managed by `GhostTraceManager`

---

## Testing Quirks

- Test files: `test_*.py` at repo root (not in subdirectory)
- Fixtures: minimal; tests often construct `RealityCompiler` with `get_32d_config()`
- Async tests: use `pytest-asyncio` (implied by async code)
- State store tests: use temporary DB paths
- Property tests: require `hypothesis` (in dev deps)
- Slow tests: marked `@pytest.mark.slow` — run separately in CI if needed

---

## Common Gotchas

1. **Import paths**: Package is `reality_compiler`, not `reality-compiler` (hyphen vs underscore)
2. **Async initialization**: `RealityCompiler` requires `await compiler.initialize()` before use
3. **Config objects**: Use `RealityCompilerConfig` (Pydantic v2) — fields use `_val` suffix (e.g., `alpha_val`)
4. **Excluded directories**: `cathedral/`, `archive/`, `build/`, `dist/`, `extension/` are not part of the package
5. **Mypy strictness**: `disallow_untyped_defs = True` for `reality_compiler.*` — add type annotations
6. **Ruff per-file ignores**: `test_*.py` ignores `S101` (assert) and `PT011` (pytest mark)

---

## References

- `settings.yaml` — full system configuration (v_arc limits, daemon params, etc.)
- `pyproject.toml` — build, test, lint, typecheck, coverage, mutmut config
- `pytest.ini` — test discovery, markers, exclusions
- `ruff.toml` / `[tool.ruff]` in pyproject — lint/format rules
- `mypy.ini` / `[tool.mypy]` in pyproject — type checking rules
- `.github/workflows/ci.yml` — CI pipeline
- `mcp.json` — MCP server configuration
- `reality_compiler/__init__.py` — public API surface
