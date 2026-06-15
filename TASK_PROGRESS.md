# Task Progress: Codebase Stabilization

## Phase 0: Unblock Critical Bugs (Immediate) - COMPLETED
- [x] Fix B1: `compute_lagrangian()` API mismatch (compiler.py vs lagrangian.py)
- [x] Fix B2: Logging `message` key collision in ghost_trace.py
- [x] Fix B4: `GlitchonConfig` duplicate definitions (config.py vs glitchon/detector.py)
- [x] Fix B5: `LacunonSignature` duplicate (reality_compiler.py vs operators/determinacy.py)
- [x] Fix B6: `compute_controllability` triple-defined (3 locations)
- [x] Fix B7: Move `SedenionStateMapper` to `field/mapping.py`
- [x] Fix B8: Move `FormalOperator`/`hopf_algebraic_merge` to `operators/algebra.py`
- [x] Fix B9: `max_lagrangian_terms` parameter handling
- [x] Fix B10: `rerun_missing_std` attribute error
- [x] Install missing dependencies (mcp, hypothesis, ruff, mypy, pytest-cov, pytest-mock)

## Phase 1: Structure & Configuration (Week 1) - COMPLETED
- [x] Add `pyproject.toml` with ruff, mypy, pytest config
- [x] Pipeline decomposition: split `compile_reality` into stages
- [x] Complete module structure (C1): move classes to proper files
- [x] Pydantic Settings for configuration (B1)

## Phase 2: Observability & Event Sourcing (Week 2) - IN PROGRESS
- [ ] A3: Event-sourced compilation - emit CompilationEvent at each pipeline stage
- [ ] B4: Event-sourced ghost traces - model ghost traces as CollapseEvent with replay/branch/merge
- [ ] D1: FastMCP with Pydantic tool schemas - auto-generates OpenAPI/JSON Schema with validation

## Phase 3: Mathematical Rigor (Week 3) - NOT STARTED
- [ ] C6: Formal bridge adjunction
- [ ] C2: True sedenion algebra

## Phase 4: Quality Gates (Week 4) - NOT STARTED
- [ ] X1: Property-based tests
- [ ] X2: Mutation testing
- [ ] X4: Golden master tests

## Current Focus: A3 - Event-sourced compilation