"""
Protocol definitions for RealityCompiler infrastructure interfaces.
These protocols define the contracts that pipeline stages depend on,
allowing stub implementations to satisfy type checking while
real implementations provide actual functionality.

ENFORCEMENT: Any production code importing from 'reality_compiler.stubs'
will trigger a mypy error via the stub_detection plugin.
"""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable

import numpy as np
from numpy.typing import NDArray

from reality_compiler.types import RealityAxis


@runtime_checkable
class OperatorProtocol(Protocol):
    """Contract for formal operators in the algebraic kernel."""

    name: str
    domain_type: type
    codomain_type: type

    def apply(self, state: Any) -> Any: ...

    def coproduct(self) -> tuple[OperatorProtocol, OperatorProtocol]: ...

    def antipode(self) -> OperatorProtocol: ...

    def toffoli_rail(
        self, control1: OperatorProtocol, control2: OperatorProtocol, target: Any
    ) -> Any: ...

    def associator(self, b: OperatorProtocol, c: OperatorProtocol, state: Any) -> Any: ...

    def algebroid_check(self, other: OperatorProtocol, state: Any) -> float: ...

    def hopf_algebroid_associator(
        self, b: OperatorProtocol, c: OperatorProtocol, state: Any
    ) -> float: ...

    def commutator(self, other: OperatorProtocol | float, state: Any) -> float: ...

    def commutator_norm(self, other: OperatorProtocol) -> float: ...

    def adjoint(self) -> OperatorProtocol: ...


@runtime_checkable
class TorsionProtocol(Protocol):
    """Contract for torsion tensor operations."""

    matrix: NDArray[np.float64]
    dimension: int

    @property
    def magnitude(self) -> float: ...

    def spectral_radius(self) -> float: ...

    def trilinear_functional(
        self, u: NDArray[np.float64], v: NDArray[np.float64], w: NDArray[np.float64]
    ) -> float: ...

    @classmethod
    def create_identity(cls, dim: int) -> TorsionProtocol: ...


@runtime_checkable
class GlitchonProtocol(Protocol):
    """Contract for glitchon detection."""

    config: Any
    glitch_detected: bool
    last_glitch_signal: dict[str, Any] | None
    _recursion_depth: int

    def detect(
        self,
        l_d_score: float,
        torsion_tensor: TorsionProtocol,
        lacunon_charges: list[float],
        input_signal: str | None = None,
        annihilation_energy: float = 0.0,
        recursion_depth: int = 0,
        actual_field: NDArray[np.float64] | None = None,
        expected_field: NDArray[np.float64] | None = None,
    ) -> bool: ...

    def reset_recursion_depth(self) -> None: ...


@runtime_checkable
class FoldTransitionProtocol(Protocol):
    """Contract for fold transition handling."""

    config: Any
    _recursion_depth: int

    @property
    def recursion_depth(self) -> int: ...

    def reset_recursion_depth(self) -> None: ...

    def trigger(
        self,
        glitch_signal: dict[str, Any],
        input_signal: str,
        current_eta: float,
        current_proxy: float,
    ) -> dict[str, Any]: ...


@runtime_checkable
class MemoryProtocol(Protocol):
    """Contract for memory lattice operations."""

    _max_memory: int
    _memory_lattice: dict[str, dict[str, Any]]
    _memory_order: list[str]

    def anchor(
        self,
        label: str,
        why: str,
        weight: float,
        coordinate: str,
        alliance: float = 0.0,
        torsion_residue: NDArray[np.float64] | None = None,
    ) -> str: ...

    def forget_low_resonance(self, threshold: float = 0.2) -> None: ...

    def get(self, anchor_id: str) -> dict[str, Any] | None: ...

    def get_all(self) -> dict[str, dict[str, Any]]: ...

    def __len__(self) -> int: ...

    def __contains__(self, anchor_id: str) -> bool: ...

    def get_latest_anchor_id(self) -> str | None: ...

    def get_anchor(self, anchor_id: str) -> dict[str, Any] | None: ...

    @property
    def anchors(self) -> dict[str, dict[str, Any]]: ...


@runtime_checkable
class StateStoreProtocol(Protocol):
    """Contract for state persistence."""

    db_path: str

    async def initialize(self) -> None: ...

    async def save_anchor(self, anchor_id: str, data: dict[str, Any]) -> None: ...

    async def save_event(self, event: dict[str, Any]) -> None: ...

    async def save_run(
        self, run_id: str, request: dict[str, Any], result: dict[str, Any]
    ) -> None: ...

    async def get_anchor(self, anchor_id: str) -> dict[str, Any] | None: ...

    async def list_anchors(self, limit: int = 100) -> list[dict[str, Any]]: ...

    async def search_similar_anchors(
        self, query_vector: list[float], limit: int = 5
    ) -> list[dict[str, Any]]: ...

    async def prune_anchors(self, threshold: float) -> None: ...


@runtime_checkable
class LagrangianProtocol(Protocol):
    """Contract for Lagrangian computation."""

    def compute_lagrangian(
        self,
        delta_field: NDArray[np.float64],
        missing_field: NDArray[np.float64],
        torsion_tensor: TorsionProtocol,
        alpha: float,
        beta: float,
        gamma: float,
        theta: float,
        eta: float,
        pt_symmetry_balance: float = 1.0,
        max_terms: int = 4,
        annihilation_energy: float = 0.0,
        **kwargs: Any,
    ) -> float: ...


@runtime_checkable
class RouterProtocol(Protocol):
    """Contract for intent routing."""

    partitions: dict[str, Any]
    boundary_threshold: float
    tunnel_energy_scale: float

    def route(self, intent_vector: NDArray[np.float64] | RealityAxis) -> Any: ...

    @classmethod
    def from_axes(cls, axes: RealityAxis | None = None) -> RouterProtocol: ...


@runtime_checkable
class GhostTraceProtocol(Protocol):
    """Contract for ghost trace management."""

    ghost_traces: list[dict[str, Any]]

    def store(
        self,
        error: Exception,
        lacunon_charges: list[float],
        torsion_residue: NDArray[np.float64] | None = None,
    ) -> str: ...

    def get_reinjector(
        self, ghost_trace_id: str, current_eta: float, current_coherence_proxy: float
    ) -> dict[str, Any] | None: ...

    def get_latest(self) -> dict[str, Any] | None: ...

    def __len__(self) -> int: ...
