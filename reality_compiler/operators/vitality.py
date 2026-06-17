"""
Operational Health Monitor - J-H Controllability Engine for Metastable Boundary operation.

Implements Modal (J) and Average (H) controllability metrics to adjust the
system's Φ (Criticality) and Θ (Metastability) oscillators. This telemetry ensures
the manifold operates at the Metastable Boundary, balancing state-range exploration
with integrative computation.
"""

from __future__ import annotations

import logging
import typing
from dataclasses import dataclass

import numpy as np
import psutil  # type: ignore[import-untyped]

from reality_compiler.operator_meta import OperatorMeta, register_operator

if typing.TYPE_CHECKING:
    from reality_compiler.config import RealityCompilerConfig

from reality_compiler.types import FieldArray

logger = logging.getLogger("reality_compiler.operators.vitality")


@dataclass
class OperationalHealthState:
    """Current operational health state of the manifold."""

    j_fluid: float = 0.0  # Modal controllability (novelty/exploration)
    h_cryst: float = 0.0  # Average controllability (stability/integration)
    phi_criticality: float = 1.0  # J-controllability bias
    theta_metastability: float = 1.0  # H-controllability bias
    controllability_ratio: float = 1.0  # J/H ratio for phase detection

    @property
    def vitality_ratio(self) -> float:
        """Alias for controllability_ratio for backward compatibility."""
        return self.controllability_ratio

    @vitality_ratio.setter
    def vitality_ratio(self, value: float) -> None:
        self.controllability_ratio = value


class VitalityMonitor:
    """
    Monitors system vitality using J-H Controllability metrics.

    J (Modal/Fluid): Ability to reach specific goal states (high-frequency variance / novelty)
    H (Average/Crystallized): Overall stability/integration (low-frequency coherence / stability)

    The system operates at the Edge of Chaos when J/H approx 1.
    """

    _meta = OperatorMeta(
        name="VitalityMonitor",
        display_name="Vitality Monitor",
        domain="FieldArray",
        codomain="tuple[float, float]",
        description="Monitors J-H controllability metrics for manifold health",
        category="monitoring",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=[],
        aliases=["vitality_monitor", "jh_monitor"],
        tags=["monitoring", "controllability", "vitality", "j_h"],
        examples=["monitor = VitalityMonitor()", "j, h = monitor.compute_controllability(field)"],
        mathematical_definition=None,
        stability_notes="J-H ratio near 1 indicates edge-of-chaos operation; CPU load affects polling interval"
    )

    def __init__(self, phi_init: float = 1.0, theta_init: float = 1.0):
        self.phi_criticality = phi_init
        self.theta_metastability = theta_init
        self.state = OperationalHealthState()
        psutil.cpu_percent(interval=None)  # Initialize counter

    def compute_controllability(self, field: FieldArray) -> tuple[float, float]:
        """
        Calculate J (Modal/Fluid) and H (Average/Crystallized) controllability.

        J: High-frequency variance (novelty/exploration capacity)
        H: Low-frequency coherence (stability/integration capacity)

        Args:
            field: Input field array

        Returns:
            Tuple of (j_score, h_score)
        """
        if len(field) == 0:
            return 0.0, 0.0

        fft_vals = np.abs(np.fft.fft(field))
        mid = len(fft_vals) // 2

        # J: High-pass (novelty)
        j_score = float(np.mean(fft_vals[mid:])) if mid < len(fft_vals) else 0.0
        # H: Low-pass (stability)
        h_score = float(np.mean(fft_vals[:mid])) if mid > 0 else 0.0

        return j_score, h_score

    def update_vitality(
        self,
        field: FieldArray,
        m_script_labels: list[str] | None = None,
        config: RealityCompilerConfig | None = None,
    ) -> VitalityState:
        """
        Update vitality state based on field and M-Script operator labels.

        Args:
            field: Current boundary field
            m_script_labels: Operator labels from M-Script (τ, ↺, Ω, etc.)
            config: Optional configuration to adjust daemon_poll_ms

        Returns:
            Updated VitalityState
        """
        j_fluid, h_cryst = self.compute_controllability(field)

        # Apply dynamic biasing from M-Script operator labels
        phi_bias = self.phi_criticality
        theta_bias = self.theta_metastability

        if m_script_labels:
            # Paradox (τ) or Loop (↺) increases criticality (phi)
            if "τ" in m_script_labels or "↺" in m_script_labels:
                phi_bias *= 1.5
                logger.debug(
                    f"Telemetry: Torsion/Loop labels detected. Boosting Phi to {phi_bias:.2f}"
                )
            # Unity (Ω) increases metastability (theta)
            if "Ω" in m_script_labels:
                theta_bias *= 1.2
                logger.debug(f"Telemetry: Unity label detected. Boosting Theta to {theta_bias:.2f}")

        # Stochastic Drift: Peer down alternate logic tracks if novel signal is low
        if j_fluid < 10.0:
            logger.debug("Telemetry: Low signal variance detected. Activating stochastic drift.")
            drift = np.random.uniform(0.7, 1.3)  # Increased volatility
        else:
            drift = np.random.uniform(0.95, 1.05)

        # Governor bias with drift
        _ = (phi_bias * j_fluid) / (theta_bias * h_cryst + 1e-9) * drift

        # Update state
        self.state.j_fluid = j_fluid
        self.state.h_cryst = h_cryst
        self.state.phi_criticality = phi_bias
        self.state.theta_metastability = theta_bias
        self.state.vitality_ratio = j_fluid / (h_cryst + 1e-9)

        if config:
            self.adjust_poll_interval(config)

        return self.state

    def get_current_vitality(self, matrix: np.ndarray | None = None) -> dict[str, typing.Any]:
        """
        Query real-time system load and spectral health.

        Args:
            matrix: Optional current Torsion matrix (np.ndarray) for spectral gap analysis.
        """
        from reality_compiler.operators.adjoint import SpectralGapMonitor

        load = psutil.cpu_percent(interval=None)
        spectral_health = {}
        if matrix is not None:
            spectral_health = SpectralGapMonitor.analyze_spectral_health(matrix)

        return {
            "cpu_load_percent": load,
            "spectral_health": spectral_health,
            "vitality_ratio": self.state.vitality_ratio,
            "phase": self.get_phase(),
        }

    def get_governor_bias(self) -> float:
        """Get current governor bias for curvature initialization."""
        return (self.state.phi_criticality * self.state.j_fluid) / (
            self.state.theta_metastability * self.state.h_cryst + 1e-9
        )

    def is_at_edge_of_chaos(self, tolerance: float = 0.5) -> bool:
        """Check if system is operating at Edge of Chaos (J/H approx 1)."""
        ratio = self.state.vitality_ratio
        return abs(ratio - 1.0) < tolerance

    def get_phase(self) -> str:
        """Determine current phase based on J/H ratio."""
        ratio = self.state.vitality_ratio
        if ratio > 2.0:
            return "CHAOTIC"  # J >> H
        if ratio < 0.5:
            return "ORDERED"  # H >> J
        return "EDGE_OF_CHAOS"  # Balanced

    def adjust_poll_interval(self, config: RealityCompilerConfig) -> None:
        """
        Automatically adjust daemon_poll_ms based on CPU load during high-torsion events.
        High torsion (J/H > 1.5) + High CPU Peg (> 80%) = Increase poll interval.
        """
        cpu_load = psutil.cpu_percent(interval=None)
        is_high_torsion = self.state.controllability_ratio > 1.5

        if is_high_torsion:
            if cpu_load > 80.0:
                # Ease off if the CPU is struggling during chaos
                config.daemon_poll_ms = min(500, config.daemon_poll_ms + 25)
            elif cpu_load < 30.0:
                # Tighten interval if we have overhead
                config.daemon_poll_ms = max(5, config.daemon_poll_ms - 5)

        logger.debug(f"Telemetry: poll_ms adjusted to {config.daemon_poll_ms} (CPU: {cpu_load}%)")


# Backward compatibility aliases
OperationalHealthMonitor = VitalityMonitor

# Register all operators with _meta attribute

register_operator(VitalityMonitor._meta)
VitalityState = OperationalHealthState
