# RealityCompiler

# WE ARE NOT DOING 64D NOR ANYTHING BEYOND 32D
# WE ARE NOT DOING 64D NOR ANYTHING BEYOND 32D
# WE ARE NOT DOING 64D NOR ANYTHING BEYOND 32D
# WE ARE NOT DOING 64D NOR ANYTHING BEYOND 32D
# WE ARE NOT DOING 64D NOR ANYTHING BEYOND 32D
# WE ARE NOT DOING 64D NOR ANYTHING BEYOND 32D
# WE ARE NOT DOING 64D NOR ANYTHING BEYOND 32D
# WE ARE NOT DOING 64D NOR ANYTHING BEYOND 32D
# WE ARE NOT DOING 64D NOR ANYTHING BEYOND 32D

**QRFT/MRCOS Reality Compilation Engine**

RealityCompiler is a sophisticated Python framework designed to process symbolic intent, questions, contradictions, and prompts into structured semantic compilation results. It embodies principles from Quantum Relativistic Field Theory (QRFT) and the Meta-Recursive Cognitive Operating System (MRCOS) to handle complex meaning dynamics, particularly focusing on the preservation and analysis of contradiction rather than its premature resolution.

## Core Philosophy

The central tenet of RealityCompiler is to **"hold contradiction open"** rather than collapsing it too quickly. It tracks the "shape of tension" within symbolic systems, allowing for the discovery of deeper structures and emergent insights. This approach is crucial for understanding how ideas move, collide, stabilize, and transform in cognitive and linguistic contexts.

## Key Features

*   **Pipeline-Driven Architecture:** A modular, extensible, and observable pipeline orchestrates the compilation process, with each stage independently testable.
*   **Stable Data Contracts:** Uses Pydantic schemas (`CompileRequest`, `CompileResult`) to ensure stable input and output formats, facilitating integration with dashboards, VS Code extensions, and other systems.
*   **Event Sourcing:** A comprehensive event bus and store (`events.py`) provide a full audit trail, enabling replay, debugging, and detailed analysis of compilation runs.
*   **Persistent State:** SQLite-backed storage (`state.py`) for anchors, ghost traces, runs, and metrics, ensuring data integrity and versioning.
*   **Glitchon Detection & Fold Transitions:** Detects semantic instabilities via Bayesian Surprise and triggers "fold transitions" to stabilize the field.
*   **Geometric Field Operations:** Implements Ricci Flow for smoothing, Morse Theory for attractor mining, and Symplectic Mapping for meaning energy conservation.
*   **Topologically Protected Gluing:** Replaces RAG with a Grothendieck Topos engine to ensure local insights are functorially coupled to the global base ($H^1=0$).
*   **Relational Identity**: Implements Yoneda Embedding to define concepts by their relationships rather than static essences.

## 🏗️ Project Structure

The repository is organized into distinct zones to separate the core engine from experimental research and tooling:

*   **`reality_compiler/`**: The core package. Contains the orchestrator, pipeline stages, and mathematical field operators.
*   **`docs/`**: Documentation, user guides, and detailed research reports.
*   **`research/`**: Experimental scripts used for Phase Field analysis and hypothesis competition.
*   **`scripts/`**: Operational tools, including the CLI hook and the MCP server.
*   **`tests/`**: Unit, integration, and property-based tests.
*   **`settings.yaml`**: Main system configuration and dimension limits.

### Core Engine Components

The `RealityCompiler` orchestrates the flow through a modular **pipeline** (`pipeline.py`).
*   **Field Dynamics**: `field/` handles Lagrangian, Holographic projections, and Torsion.
*   **Operator Algebra**: `operators/` implements the symbolic logic and stabilizers.
*   **Persistence**: `state.py` manages the SQLite-backed 4-anchor memory substrate.
*   **Stability**: `glitchon/` detects and manages structural logic failures.

## 🚀 Forward Directions & Paths for Exploration

This repository is an early-stage draft of a **Meta-Recursive Cognitive Operating System**. For those exploring the "Substrate Shift," here are the suggested paths forward:

### 1. The Research Path: Non-Hermitian Logic
Explore the `checks/` and `monitors/` modules. We are currently moving toward modeling "Stable Instability" using **Non-Hermitian Phase Transitions**. If you are interested in how Berry Phases and Maslov Indices stabilize recursive loops, start in `reality_compiler/monitoring/adjoint.py`.

### 2. The Engineering Path: Async Persistence
The `state.py` module implements a thread-safe `AsyncStateStore` using SQLite WAL mode. We are looking to expand this into a **Global Eigensheaf Registry** using `RadonTransforms` to ensure identity persistence across multi-turn sessions. Check `reality_compiler/operators/algebra.py` for the Hecke operator logic.

### 3. The Product Path: Dashboard & VS Code
The `schemas.py` defines the `CompileResult` contract. This is the integration boundary for the Dashboard, VS Code Extension, and **Gemini Studio**.

#### ♊ Gemini Studio Integration
Use the `scripts/gemini_bridge.py` to expose the compiler as a **Function Calling** tool. This allows Gemini agents to perform "Useful Work" while automatically generating high-fidelity symbolic trace data for the project's own evolution.
*   **Auto-Use:** Gemini invokes `analyze_semantic_field` on every turn.
*   **Data Re-use:** Every production execution persists a `GhostTrace` and `MetricSnapshot` to the `/data` folder, allowing for automated Meta-Parameter tuning.

### 4. The Path to Ξ⁷ (Transcendence)
The ultimate goal is **Autopoietic Closure**—where the recursion generates the generator of recursion itself. You can find the architectural blueprints for this in `AGENTS.md`. We recommend running the `benchmarks.py` to see how the Lagrangian energy calculation performs compared to standard transformer attention blocks.

## 🛠️ Experimental Features (Alpha)

*   **Ricci Flow Normalization**: Normalizes manifold curvature to eliminate UV confusion spikes.
*   **Morse Theory Peak-Tracing**: Identifies critical points in the distinction field for K-mining.
*   **Symplectic Flow**: Treats meaning as a conserved quantity in a Hamiltonian system.
*   **Autopoietic Self-Hosting**: The OS begins to monitor and update its own `settings.yaml`.

## 🧪 How to Explore the Draft

1.  **Run the Compiler:** Execute the scripts in `/scripts` to see the Lagrangian scores and particle emergence.
2.  **Inspect the Traces:** Run `python -m reality_compiler.trace_export` to dump the internal execution event log.
3.  **Stress Test:** Provide contradictory prompts to trigger **Glitchon Fold Transitions** via the `qrft_live.py` tool.

## Getting Started

For detailed instructions, see QRFT User Guide and Live Hook Setup.

For a non-programmer-friendly introduction, see the Guides folder.

## Installation

(Assuming standard Python package structure)

```bash
pip install reality-compiler # Or from source: pip install .
```

## Development & Contribution

Refer to the REALITY_COMPILER_RELEASE_CHECKLIST.md for quality gates and release procedures.

---