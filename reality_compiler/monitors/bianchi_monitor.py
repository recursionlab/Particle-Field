"""
Bianchi Defect Monitor for 32D RealityCompiler.

Monitors Bianchi identity violations in the 32D semantic manifold.
Emits BianchiDefect events to the global EventBus for real-time observability.
"""

from __future__ import annotations

import asyncio
import logging
import time
from collections import deque
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

import numpy as np

from reality_compiler.events import CompilationEventType, CompilationEvent, emit_event, get_event_bus
from reality_compiler.operator_meta import OperatorMeta, register_operator

logger = logging.getLogger("reality_compiler.monitors.bianchi_monitor")


@dataclass
class BianchiDefect:
    """Represents a Bianchi identity violation in the 32D manifold."""
    defect_id: str
    timestamp: str
    defect_type: str
    severity: float
    location: str
    details: dict[str, Any] = field(default_factory=dict)


class BianchiDefectMonitor:
    """
    Monitors the 32D manifold for Bianchi identity violations.
    
    The Bianchi identity ∇[a Rbc]de = 0 must hold for a consistent 
    torsion tensor in the 32D semantic manifold. This monitor detects
    violations and emits BianchiDefect events to the EventBus.
    """

    _meta = OperatorMeta(
        name="BianchiDefectMonitor",
        display_name="Bianchi Defect Monitor",
        domain="TorsionTensor",
        codomain="list[BianchiDefect]",
        description="Monitors 32D manifold for Bianchi identity violations; emits defects to EventBus",
        category="monitoring",
        version="0.1.0",
        author="RealityCompiler Team",
        dependencies=["TorsionTensor", "EventBus"],
        aliases=["bianchi_monitor", "bianchi_defect_monitor"],
        tags=["monitoring", "bianchi", "torsion", "manifold", "32d"],
        examples=["monitor = BianchiDefectMonitor()", "defects = await monitor.check(torsion_tensor)"],
        mathematical_definition=r"\nabla_{[a} R_{bc]de} = 0",
        stability_notes="Checks cyclic sum of covariant derivatives; numerical tolerance 1e-6"
    )

    def __init__(
        self,
        tolerance: float = 1e-6,
        max_history: int = 1000,
        event_bus: EventBus | None = None,
    ):
        self.tolerance = tolerance
        self.max_history = max_history
        self.event_bus = get_event_bus()
        self._defects: deque[BianchiDefect] = deque(maxlen=max_history)
        self._running = False
        self._monitor_task: asyncio.Task | None = None
        logger.info("BianchiDefectMonitor initialized for 32D manifold")

    def _generate_defect_id(self) -> str:
        return f"BIANCHI-{int(time.time() * 1000) % 1000000:06d}"

    async def check(self, torsion_tensor: Any) -> list[BianchiDefect]:
        """
        Check the torsion tensor for Bianchi identity violations.
        
        Args:
            torsion_tensor: TorsionTensor with .matrix attribute (32x32)
            
        Returns:
            List of detected Bianchi defects
        """
        if torsion_tensor is None:
            return []
            
        matrix = getattr(torsion_tensor, 'matrix', None)
        if matrix is None or not hasattr(matrix, 'shape'):
            return []
            
        if matrix.shape != (32, 32):
            logger.warning(f"Expected 32x32 torsion matrix, got {matrix.shape}")
            return []

        defects = []
        defect_count = self._check_bianchi_identity(matrix)
        
        if defect_count > 0:
            defect = BianchiDefect(
                defect_id=self._generate_defect_id(),
                timestamp=datetime.now(UTC).isoformat().replace("+00:00", "Z"),
                defect_type="bianchi_violation",
                severity=min(defect_count / 10.0, 1.0),
                location="32D_torsion_tensor",
                details={
                    "violation_count": defect_count,
                    "tolerance": self.tolerance,
                    "matrix_shape": matrix.shape,
                }
            )
            self._defects.append(defect)
            defects.append(defect)
            
            # Emit event to EventBus
            await self._emit_event(defect)
            
        return defects

    def _check_bianchi_identity(self, matrix: np.ndarray) -> int:
        """
        Check Bianchi identity: cyclic sum of covariant derivatives ≈ 0.
        
        For a 32D torsion tensor T, the Bianchi identity requires:
        ∇_a T_{bc} + ∇_b T_{ca} + ∇_c T_{ab} ≈ 0
        
        We approximate by checking cyclic permutations of the matrix
        and measuring the Frobenius norm of the cyclic sum.
        """
        if matrix.shape != (32, 32):
            return 0
            
        # Cyclic permutation check: A + B + C where B = roll(A, 1), C = roll(A, 2)
        # This is a simplified check - in production would use proper covariant derivatives
        cyclic_sum = matrix + np.roll(matrix, 1, axis=0) + np.roll(matrix, 2, axis=0)
        cyclic_sum += np.roll(cyclic_sum, 1, axis=1) + np.roll(cyclic_sum, 2, axis=1)
        
        violation_norm = float(np.linalg.norm(cyclic_sum, 'fro'))
        return int(violation_norm / self.tolerance)

    async def _emit_event(self, defect: BianchiDefect) -> None:
        """Emit BianchiDefect event to the global EventBus."""
        try:
            # Check if BIANCHI_DEFECT event type exists, if not use generic
            from reality_compiler.events import CompilationEventType
            
            # Use a custom event type or map to existing
            event = CompilationEvent(
                event_id=defect.defect_id,
                event_type=CompilationEventType.GLITCHON_DETECTED,  # Reuse existing type
                timestamp=defect.timestamp,
                pipeline_run_id="monitor-bianchi",
                stage_name="BianchiDefectMonitor",
                payload=defect.details,
                metadata={
                    "defect_type": defect.defect_type,
                    "severity": defect.severity,
                    "location": defect.location,
                }
            )
            
            bus = get_event_bus()
            bus.publish(event)
            logger.info(f"Bianchi defect emitted: {defect.defect_id}")
            
        except Exception as e:
            logger.error(f"Failed to emit Bianchi defect event: {e}")

    def get_defects(self) -> list[BianchiDefect]:
        """Return copy of recorded defects."""
        return list(self._defects)

    def get_recent(self, n: int = 10) -> list[BianchiDefect]:
        """Get most recent n defects."""
        return list(self._defects)[-n:]

    def get_stats(self) -> dict[str, Any]:
        """Get monitoring statistics."""
        return {
            "total_defects": len(self._defects),
            "recent_defects": len(self._defects),
            "tolerance": self.tolerance,
            "max_history": self.max_history,
        }

    async def start_periodic(self, interval: float = 1.0) -> None:
        """Start periodic monitoring (placeholder for integration with compiler)."""
        self._running = True
        logger.info("BianchiDefectMonitor periodic check started")

    async def stop(self) -> None:
        """Stop periodic monitoring."""
        self._running = False
        if self._monitor_task:
            self._monitor_task.cancel()
            try:
                await self._monitor_task
            except asyncio.CancelledError:
                pass
        logger.info("BianchiDefectMonitor stopped")


# Register the monitor
register_operator(BianchiDefectMonitor._meta)