"""
Glitchon Hunt Heuristics - Chase logic for contradiction/paradox detection.
Based on wise-octopus chase logic patterns.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from enum import StrEnum
from typing import Any

logger = logging.getLogger("reality_compiler.glitchon.hunt")


class HuntState(StrEnum):
    """States in the glitchon hunt lifecycle."""

    IDLE = "idle"
    SCANNING = "scanning"  # Initial scan for glitchon signatures
    TRACKING = "tracking"  # Following torsion gradient
    PURSUING = "pursuing"  # Active pursuit of high-torsion region
    CONTAINING = "containing"  # Containing and folding detected glitchon
    RESOLVED = "resolved"  # Glitchon folded, hunt complete
    ESCAPED = "escaped"  # Glitchon lost (torsion dissipated)


@dataclass
class GlitchonSignal:
    """A glitchon detection signal with intensity and location."""

    intensity: float  # 0.0-1.0: How strong is the glitchon signal
    torsion: float  # Torsion magnitude at detection point
    location: str  # Location in the conceptual field
    contradiction_pair: tuple[str, str] | None = None  # The contradictory propositions
    timestamp: str = ""  # When detected
    confidence: float = 0.5  # Detection confidence


@dataclass
class HuntResult:
    state: HuntState
    signals: list[GlitchonSignal] = field(default_factory=list)
    resolved_count: int = 0
    escaped_count: int = 0
    torsion_trajectory: list[float] = field(default_factory=list)
    pursuit_path: list[str] = field(default_factory=list)


class GlitchonHunter:
    """
    Glitchon hunt heuristics engine.
    Implements chase logic: scan → track → pursue → contain → resolve.
    Based on wise-octopus chase/glitchon detection patterns.
    """

    def __init__(self, torsion_threshold: float = 0.3, pursuit_aggression: float = 0.7):
        self.state = HuntState.IDLE
        self.torsion_threshold = torsion_threshold
        self.pursuit_aggression = pursuit_aggression
        self._signals: list[GlitchonSignal] = []
        self._torsion_trajectory: list[float] = []
        self._pursuit_path: list[str] = []
        self._resolved_count = 0
        self._escaped_count = 0

    def scan(
        self, field: list[float] | None, propositions: list[dict[str, Any]] | None = None
    ) -> HuntResult:
        """Phase 1: Scan for glitchon signatures in the field."""
        if not field or len(field) < 2:
            return self._result()

        self.state = HuntState.SCANNING
        signals: list[GlitchonSignal] = []

        # Compute torsion from field gradient
        gradient = [abs(field[i + 1] - field[i]) for i in range(len(field) - 1)]
        torsion = sum(gradient) / len(gradient) if gradient else 0.0
        self._torsion_trajectory.append(torsion)

        # Detect glitchon from torsion spikes
        if torsion > self.torsion_threshold:
            intensity = min(
                (torsion - self.torsion_threshold) / (1.0 - self.torsion_threshold), 1.0
            )
            signal = GlitchonSignal(
                intensity=intensity,
                torsion=torsion,
                location=f"torsion_spike_{len(self._torsion_trajectory)}",
                confidence=min(torsion, 1.0),
            )
            signals.append(signal)
            self._signals.append(signal)
            logger.info(f"Glitchon scan: torsion={torsion:.4f}, intensity={intensity:.4f}")

        # Check for contradiction pairs in propositions
        if propositions:
            for i, p1 in enumerate(propositions):
                for p2 in propositions[i + 1 :]:
                    if self._is_contradiction(p1, p2):
                        contradiction_signal = GlitchonSignal(
                            intensity=0.8,
                            torsion=torsion,
                            location=f"contradiction_{p1.get('id', '?')}_{p2.get('id', '?')}",
                            contradiction_pair=(p1.get("id", ""), p2.get("id", "")),
                            confidence=0.9,
                        )
                        signals.append(contradiction_signal)
                        self._signals.append(contradiction_signal)
                        logger.info(
                            f"Glitchon: contradiction pair detected: {p1.get('id')} vs {p2.get('id')}"
                        )

        # Transition state based on findings
        if signals:
            self.state = HuntState.TRACKING
        else:
            # No glitchon found, stay resolved/idle
            self.state = HuntState.RESOLVED

        return self._result(signals)

    def track(self, new_field: list[float] | None) -> HuntResult:
        """Phase 2: Track glitchon movement through the field."""
        if self.state not in (HuntState.TRACKING, HuntState.PURSUING):
            return self._result()

        if not new_field or len(new_field) < 2:
            self.state = HuntState.ESCAPED
            self._escaped_count += 1
            return self._result()

        gradient = [abs(new_field[i + 1] - new_field[i]) for i in range(len(new_field) - 1)]
        torsion = sum(gradient) / len(gradient) if gradient else 0.0
        self._torsion_trajectory.append(torsion)

        # Detect torsion change (rise = pursuing, fall = escaping)
        if len(self._torsion_trajectory) >= 2:
            torsion_delta = torsion - self._torsion_trajectory[-2]

            if torsion_delta > 0.05 and torsion > self.torsion_threshold:
                self.state = HuntState.PURSUING
                self._pursuit_path.append(f"pursue_{len(self._pursuit_path)}")
            elif torsion_delta < -0.1:
                self.state = HuntState.ESCAPED
                self._escaped_count += 1
            else:
                self.state = HuntState.TRACKING

        signals = [s for s in self._signals if s.torsion > self.torsion_threshold * 0.5]
        return self._result(signals)

    def contain(self) -> HuntResult:
        """Phase 3: Contain a tracked glitchon for folding."""
        if self.state != HuntState.PURSUING:
            return self._result()

        self.state = HuntState.CONTAINING

        # Simulate containment: fold the highest-intensity signal
        if self._signals:
            target = max(self._signals, key=lambda s: s.intensity)
            logger.info(f"Glitchon contained: {target.location} (intensity={target.intensity:.4f})")

        return self._result()

    def resolve(self) -> HuntResult:
        """Resolve a contained glitchon (fold transition complete)."""
        if self.state != HuntState.CONTAINING:
            return self._result()

        self.state = HuntState.RESOLVED
        self._resolved_count += 1
        logger.info(f"Glitchon resolved. Total resolved: {self._resolved_count}")

        return self._result()

    def reset(self) -> None:
        """Reset hunter state for a new hunt cycle."""
        self.state = HuntState.IDLE
        self._signals.clear()
        self._torsion_trajectory.clear()
        self._pursuit_path.clear()

    def _result(self, signals: list[GlitchonSignal] | None = None) -> HuntResult:
        return HuntResult(
            state=self.state,
            signals=signals or self._signals,
            resolved_count=self._resolved_count,
            escaped_count=self._escaped_count,
            torsion_trajectory=self._torsion_trajectory,
            pursuit_path=self._pursuit_path,
        )

    def _is_contradiction(self, p1: dict[str, Any], p2: dict[str, Any]) -> bool:
        """Detect if two propositions form a contradiction pair."""
        # Check for opposite predicates
        opposite_pairs = {
            ("implies", "implies_not"),
            ("is", "is_not"),
            ("contains", "excludes"),
            ("supports", "contradicts"),
        }
        p1_pred = p1.get("predicate", "").lower()
        p2_pred = p2.get("predicate", "").lower()
        return (p1_pred, p2_pred) in opposite_pairs or (p2_pred, p1_pred) in opposite_pairs


class GlitchonHuntOrchestrator:
    """
    Orchestrates the full glitchon hunt lifecycle.
    Integrates with the RealityCompiler's GlitchonDetector and FoldTransition.
    """

    def __init__(self, hunter: GlitchonHunter | None = None):
        self.hunter = hunter or GlitchonHunter()
        self._hunt_log: list[HuntResult] = []

    async def execute_hunt(
        self,
        field: list[float] | None,
        propositions: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any]:
        """Execute a full hunt cycle: scan → track → pursue → contain → resolve."""
        self.hunter.reset()

        # Phase 1: Scan
        scan_result = self.hunter.scan(field, propositions)
        self._hunt_log.append(scan_result)

        if self.hunter.state == HuntState.RESOLVED:
            return self._summarize()

        # Phase 2-3: Track and pursue (for up to 5 iterations)
        for _ in range(5):
            if self.hunter.state not in (HuntState.TRACKING, HuntState.PURSUING):
                break
            track_result = self.hunter.track(field)
            self._hunt_log.append(track_result)

        # Phase 4: Contain
        if self.hunter.state == HuntState.PURSUING:
            contain_result = self.hunter.contain()
            self._hunt_log.append(contain_result)

        # Phase 5: Resolve
        if self.hunter.state == HuntState.CONTAINING:
            resolve_result = self.hunter.resolve()
            self._hunt_log.append(resolve_result)

        return self._summarize()

    def _summarize(self) -> dict[str, Any]:
        return {
            "hunt_complete": self.hunter.state == HuntState.RESOLVED,
            "final_state": self.hunter.state.value,
            "resolved": self.hunter._resolved_count,
            "escaped": self.hunter._escaped_count,
            "signals": [str(s) for s in self.hunter._signals],
            "torsion_trajectory": self.hunter._torsion_trajectory,
            "pursuit_path": self.hunter._pursuit_path,
            "phases_completed": len(self._hunt_log),
        }
