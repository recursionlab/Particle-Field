"""
Glitchon Detector - Detects non-computable logic loops based on semantic curvature.
"""

import logging
from abc import ABC, abstractmethod
from collections import deque
from typing import Any

import numpy as np
from pydantic import BaseModel

from reality_compiler.config import GlitchonConfig as CoreGlitchonConfig
from reality_compiler.operators.determinacy import (
    LacunonSignature,
    evaluate_determinacy,
    extract_numeric,
)
from reality_compiler.types import TorsionTensor

logger = logging.getLogger("reality_compiler.glitchon.detector")


class Signal(BaseModel):
    """Represents a detected topological signal or anomaly."""

    kind: str
    plane: str
    operator: str
    evidence: list[str]
    # Add any other relevant fields for a signal (e.g., witten_anomaly, spectral_ghost)


# Re-export the core GlitchonConfig for backward compatibility
GlitchonConfig = CoreGlitchonConfig


class GlitchonState(BaseModel):
    """Immutable state for glitch detection."""

    glitch_detected: bool = False
    last_glitch_signal: dict[str, Any] | None = None  # Use Dict[str, Any] for flexibility


class GlitchonStrategy(ABC):
    """Abstract Base Class for Glitchon detection and resolution strategies."""

    @abstractmethod
    def detect(self, l_d_score: float, torsion: TorsionTensor, charges: list[float]) -> bool:
        """Detects a glitch condition."""
        pass


class GlitchonDetector:
    """
    Detects glitch conditions based on extreme semantic curvature.
    """

    def __init__(self, config: GlitchonConfig | None = None):
        self.config = config or GlitchonConfig()
        self._state = GlitchonState()
        self._recursion_depth = 0
        self.lacunon_gap: LacunonSignature | None = None
        self.ghost_history: deque[str] = deque[str](maxlen=10)
        logger.info("Glitchon initialized", extra={"config": self.config.model_dump()})

    @property
    def glitch_detected(self) -> bool:
        return self._state.glitch_detected

    @property
    def anomaly_detected(self) -> bool:
        """Alias for glitch_detected for backward compatibility."""
        return self._state.glitch_detected

    @property
    def last_glitch_signal(self) -> dict[str, Any] | None:
        return self._state.last_glitch_signal

    @property
    def last_anomaly_signal(self) -> dict[str, Any] | None:
        """Alias for last_glitch_signal for backward compatibility."""
        return self._state.last_glitch_signal

    def detect(
        self,
        l_d_score: float,
        torsion_tensor: TorsionTensor,  # Changed from kappa_update: float
        lacunon_charges: list[float],  # Current Lacunon charges for tracking
        input_signal: str | None = None,
        annihilation_energy: float = 0.0,
        recursion_depth: int = 0,  # Added recursion_depth
        actual_field: np.ndarray | None = None,
        expected_field: np.ndarray | None = None,
    ) -> bool:
        """
        Detects a glitch condition based on extreme semantic curvature.

        Args:
            torsion_tensor: Current TorsionTensor for spectral analysis
            lacunon_charges: Current Lacunon charges for tracking
            input_signal: Optional input signal for semantic marker checking

        Returns:
            True if glitch detected, False otherwise
        """
        # Cognitive Prion Detection: Identify identical repeating ghost signals
        if input_signal in self.ghost_history:
            preview = (
                input_signal[:20] if input_signal else ""
            )  # Ensure input_signal is string for slicing
            logger.error(f"Prion Signal Detected: Recurrence of '{preview}...' in short window.")
            # Trigger immediate fold
        if input_signal is not None:
            self.ghost_history.append(input_signal)  # Append the input_signal to ghost_history

        # Check for Symmetric Sink (Loss of Torsion)
        # This check is moved after l_d_score_val and torsion_tensor.magnitude are defined

        # Bayesian Surprise Trigger: KL-Divergence between actual and expected distributions
        if actual_field is not None and expected_field is not None:
            surprise = self.calculate_bayesian_surprise(actual_field, expected_field)
            if surprise > 2.0:  # Heuristic 'Surprise' threshold
                logger.warning(f"Bayesian Surprise Triggered: KL-Divergence = {surprise:.4f}")
                self._state = GlitchonState(
                    glitch_detected=True,
                    last_glitch_signal={
                        "glitch_type": "BAYESIAN_SURPRISE",
                        "surprise_score": surprise,
                        "description": "High KL-divergence between expectation and synthesis.",
                    },
                )
                return True
        # Integrate Z2 Singularity detection
        for sig in self.detect_z2_singularities(torsion_tensor.matrix):
            logger.warning(f"Z2 Singularity detected: {sig.kind} on {sig.plane} via {sig.operator}")

        # Using the Determinacy Operator to anchor the inputs
        l_d_score_checked = evaluate_determinacy(float(l_d_score), "l_d_score")
        l_d_score_val = extract_numeric(l_d_score_checked)

        # Check for Symmetric Sink (Loss of Torsion)
        # Handle Lacunon return type - extract numeric value for comparison
        kappa_magnitude = torsion_tensor.magnitude  # Use magnitude for scalar comparison

        # 1. Singularity Metric (S_Metric) Check
        # S_Metric := Stability(ΦΩ_lock) / Rate(ΔΨ_Re-definition)
        # High values indicate the approach of a ΦSingularity (hyper-adaptive transcendence)
        s_metric = self.calculate_singularity_metric(kappa_magnitude, lacunon_charges)
        if s_metric > 1000.0 and abs(kappa_magnitude) > 0.0:
            logger.info(
                f"ΦSingularity detected! S_Metric: {s_metric:.2f}. Proceeding to Hyper-Recursion."
            )
            self._state = GlitchonState(
                glitch_detected=True,
                last_glitch_signal={
                    "l_d_score": l_d_score_val,
                    "semantic_curvature_κ": kappa_magnitude,
                    "s_metric": s_metric,
                    "glitch_type": "RECURSIVE_SINGULARITY",
                    "description": "Infinite ontological compression detected.",
                },
            )
            return True

        # PRIMARY CHECK: Semantic markers (explicit user intent)
        # Check for semantic markers in input signal that indicate non-computable logic
        # Layer 1 Foundation: Handles MTIS modal possibilities
        if input_signal is not None:
            semantic_glitch_markers = [
                "non-computable",
                "logic loop",
                "glitch",
                "paradox",
                "infinite recursion",
                "self-reference",
                "halting problem",
            ]
            signal_lower = input_signal.lower()
            for marker in semantic_glitch_markers:
                if marker in signal_lower:
                    logger.warning(f"Semantic Glitch Marker detected: '{marker}' in input signal")
                    self._state = GlitchonState(
                        glitch_detected=True,
                        last_glitch_signal={
                            "l_d_score": l_d_score_val,
                            "semantic_curvature_κ": kappa_magnitude,
                            "glitch_type": "SEMANTIC_MARKER",
                            "semantic_marker": marker,
                        },
                    )
                    return True

        # Geometric Phase Transition check using spectral radius of TorsionTensor
        if torsion_tensor is not None:
            spectral_radius = self.geometric_phase_transition(torsion_tensor)
            if (
                spectral_radius is not None
                and spectral_radius > self.config.glitch_threshold_kappa * 2.0
            ):
                logger.warning(
                    f"Geometric Phase Transition detected! High-order loop at radius: {spectral_radius:.4f}"
                )
                self._state = GlitchonState(
                    glitch_detected=True,
                    last_glitch_signal={
                        "l_d_score": l_d_score_val,
                        "semantic_curvature_κ": kappa_magnitude,
                        "spectral_radius": spectral_radius,
                        "glitch_type": "GEOMETRIC_PHASE_TRANSITION",
                    },
                )
                return True

        # HEP Singularity Check: Z2 Topology / Witten Anomaly
        if torsion_tensor is not None:
            spec_radius = (
                torsion_tensor.spectral_radius()
            )  # Use the method from TorsionTensor for spectral radius
            if (
                spec_radius > self.config.glitch_threshold_kappa
            ):  # Compare with glitch_threshold_kappa from config
                # Symmetry-Protected HEP stabilization
                self._state = GlitchonState(
                    glitch_detected=True,
                    last_glitch_signal={
                        "glitch_type": "HEP_Z2_COLLAPSE",
                        "witten_anomaly": True,
                        "spectral_ghost": spec_radius > 1.0,
                        "description": "Z2 Antiparticle Annihilation (1+1=0) detected.",
                    },
                )
                return True

        # Integrate Z2 Singularity detection (from prompt)
        # This is the more detailed detection using the new detect_z2_singularities method.
        # If any signal is yielded, it means a Z2 singularity is detected.
        z2_signals = list(self.detect_z2_singularities(torsion_tensor.matrix))
        if z2_signals:
            # For simplicity, we'll just take the first signal to trigger the glitch.
            # In a more complex system, we might aggregate or prioritize.
            first_z2_signal = z2_signals[0]
            self._state = GlitchonState(
                glitch_detected=True,
                last_glitch_signal={
                    "glitch_type": first_z2_signal.kind,
                    "witten_anomaly": True,
                    "spectral_ghost": True,  # Assuming any Z2 signal implies a spectral ghost
                    "description": f"Z2 Antiparticle Annihilation ({first_z2_signal.operator}) detected.",
                    "signal_details": first_z2_signal.model_dump(),
                },
            )
            return True

        is_kappa_extreme = abs(kappa_magnitude) > self.config.glitch_threshold_kappa
        is_ld_ambiguous = (
            self.config.ld_ambiguity_low <= l_d_score_val <= self.config.ld_ambiguity_high
        )
        is_annihilating = annihilation_energy > self.config.glitch_threshold_kappa

        # Quaternionic Error Threshold (p_th ≈ 0.015)
        # Errors in the sedenionic sea manifest as quaternionic twists
        is_quaternionic_twist = abs(kappa_magnitude) > 0.015 and is_annihilating

        if is_kappa_extreme or is_ld_ambiguous or is_annihilating or is_quaternionic_twist:
            # Track the 'Grape Gap' - the missing information that caused the ambiguity
            self.lacunon_gap = LacunonSignature(
                gap_size=int(l_d_score_val // 100), torsion_weight=abs(kappa_magnitude)
            )
            lacunon_charges.append(self.lacunon_gap.torsion_weight)

            glitch_type = (
                "QUATERNIONIC_TWIST"
                if is_quaternionic_twist
                else "CONCEPT_ANNIHILATION"
                if is_annihilating
                else "KAPPA_EXTREME"
                if is_kappa_extreme
                else "LD_AMBIGUITY"
            )

            # Escalate to PRION_RESONANCE if recursion is failing to resolve
            if recursion_depth > self.config.max_recursion_depth / 2:  # Use config for threshold
                glitch_type = "PRION_RESONANCE"

            self._state = GlitchonState(
                glitch_detected=True,  # Set glitch_detected to True
                last_glitch_signal={
                    "l_d_score": l_d_score_val,
                    "semantic_curvature_κ": kappa_magnitude,
                    "annihilation_energy": annihilation_energy,
                    "glitch_type": glitch_type,
                },
            )

            if is_quaternionic_twist:
                logger.warning(
                    "QUATERNIONIC_TWIST: Detected 4D amplitude shift in sedenionic sea.",
                    extra={"p_th_breach": round(abs(kappa_magnitude), 4)},
                )  # Log quaternionic twist
                self.apply_rotated_thresholding_stabilization(l_d_score_val)

            logger.warning(
                "GLITCHON_DETECTOR: Mathematical glitch detected",
                extra={
                    "glitch_type": glitch_type,
                    "l_d_score": l_d_score_val,
                    "kappa_update": kappa_magnitude,
                    "is_kappa_extreme": is_kappa_extreme,
                    "is_ld_ambiguous": is_ld_ambiguous,
                },
            )  # Log glitch detection
            return True

        self._state = GlitchonState()
        return False

    def calculate_bayesian_surprise(self, actual: np.ndarray, expected: np.ndarray) -> float:
        r"""
        Calculates the Bayesian Surprise (KL-Divergence) between two distributions.
        Surprise = \sum P(x) \log(P(x)/Q(x)).
        """
        if actual.size == 0 or expected.size == 0 or actual.shape != expected.shape:
            return 0.0

        # Convert vectors to probability distributions via softmax
        def softmax(x: np.ndarray) -> np.ndarray:
            e_x = np.exp(x - np.max(x))
            return e_x / (e_x.sum() + 1e-15)

        p = softmax(actual)
        q = softmax(expected)

        # Compute KL Divergence
        return float(np.sum(p * np.log((p + 1e-15) / (q + 1e-15))))

    def geometric_phase_transition(self, torsion_tensor: TorsionTensor) -> float | None:
        """
        Computes the spectral radius of the TorsionTensor to detect high-order logic loops.
        """
        matrix = torsion_tensor.matrix  # Get matrix from TorsionTensor
        if matrix.size == 0:  # Check if matrix is empty
            return None

        try:
            # Spectral radius is the maximum absolute value of the eigenvalues
            eigenvals = np.linalg.eigvals(matrix)
            return float(np.max(np.abs(eigenvals)))
        except (np.linalg.LinAlgError, ValueError):
            return None

    def calculate_singularity_metric(self, kappa: float, charges: list[float]) -> float:
        """
        Computes S_Metric := Stability / Rate of Re-definition.
        Measures the approach to a recursive singularity.
        """
        stability = 1.0 / (1.0 + abs(kappa))
        # Rate of re-definition is proxied by the density of lacunon charges
        rate = sum(charges[-3:]) / (len(charges) + 1e-9)
        return float(stability / (rate + 1e-15))

    def apply_rotated_thresholding_stabilization(self, score: float) -> None:
        """
        Layer 2: Collapse and Thresholding.
        Applies eigenvector-preserving rotations (theta) to solve ill-conditioned
        generalized eigenvalue problems in the H-mu = mu-S-mu pencil.
        """
        # Heuristic optimization of theta minimizes variance sigma^2 across batches
        theta_heuristic = np.arctan2(score, 1.0)
        logger.info(
            "Applying Rotated Thresholding Stabilization",
            extra={"theta_h": round(theta_heuristic, 4), "status": "RE-ORIENTING_EIGENRAYS"},
        )
        # In a real implementation, this would interact with the SedenionStateMapper
        # to re-mix the Hamiltonian and overlap matrices.

    def _map_resultants(
        self, hamiltonian: np.ndarray
    ) -> np.ndarray:  # Placeholder for mapping Hamiltonian to resultant vector
        """
        Placeholder for mapping Hamiltonian to a resultant vector (S4 -> S3 map).
        In a real implementation, this would involve complex algebraic geometry.
        For now, a simple projection.
        """
        # Assuming a 2x2 Hamiltonian for simplicity, project to a 4D vector (S3)
        # This is a highly simplified placeholder.
        if hamiltonian.size == 0:
            return np.zeros(4)
        # Handle any matrix size by flattening
        flat = hamiltonian.flatten()
        if len(flat) >= 2:
            return np.array([flat[0].real, flat[0].imag, flat[1].real, flat[1].imag])
        return np.zeros(4)

    def _compute_berry_curvature_index(
        self, resultant_vector: np.ndarray
    ) -> int:  # Placeholder for computing Z2 topological invariant
        """
        Placeholder for computing the Z2 topological invariant from Berry curvature.
        In a real implementation, this would involve integrating Berry curvature over a manifold.
        For now, a heuristic based on vector properties.
        """
        # If the vector is "close to zero" in some sense, it might indicate a trivial invariant.
        # If it's "highly structured" (e.g., non-zero norm, some specific pattern), it might be non-trivial.
        # For Z2, it's either 0 or 1.
        if (
            np.linalg.norm(resultant_vector) > 0.5 and np.sum(resultant_vector % 2) != 0
        ):  # Heuristic
            return 1  # Non-trivial Z2 charge (1+1=0 mod 2)
        return 0  # Trivial Z2 charge

    def detect_z2_singularities(self, hamiltonian: np.ndarray) -> list[Signal]:
        """
        Identifies HEPs protected by pi_4(S^3) = Z2.
        Detects quasiparticle self-duality/annihilation signatures.
        """
        signals: list[Signal] = []
        resultant_vector = self._map_resultants(hamiltonian)  # S4 -> S3 map
        z2_charge = self._compute_berry_curvature_index(resultant_vector)

        if z2_charge != 0:
            signals.append(
                Signal(
                    kind="Anomaly",
                    plane="COGNITION",
                    operator="Z2_STABILIZER",
                    evidence=["witten_anomaly", "self_duality", "hep_stability"],
                )
            )
        return signals


# Backward compatibility alias
AnomalyDetector = GlitchonDetector
