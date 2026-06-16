"""
Ghost Trace Manager - Stores residues of RecursiveCollapse for future re-seeding.

GhostTraces act as Adelic Gluing points, allowing the system to use past failures
as prior initializations to overcome "Barren Plateaus". They harvest the
Identity Residue (lacunon charges and torsion context) from collapses.
"""

import logging
import uuid
from typing import Any

import numpy as np

from reality_compiler.exceptions import RecursiveCollapse

logger = logging.getLogger("reality_compiler.memory.ghost_trace")


class GhostTraceManager:
    """
    Manages GhostTraces - residues of RecursiveCollapse events.

    Each trace captures:
    - The collapse message and context
    - Lacunon charges (ontological fuel)
    - Torsion residue from Associator Failure [A,B,C] ≠ 0
    - Semantic shear components for re-seeding
    """

    def __init__(self) -> None:
        self.ghost_traces: list[dict[str, Any]] = []

    def store(
        self,
        error: RecursiveCollapse,
        lacunon_charges: list[float],
        torsion_residue: np.ndarray | None = None,
    ) -> str:
        """
        Store a GhostTrace from a RecursiveCollapse.

        Args:
            error: The RecursiveCollapse that occurred
            lacunon_charges: Current Lacunon charges for context
            torsion_residue: Residual torsion from Associator Failure [A,B,C] ≠ 0

        Returns:
            Trace ID of stored ghost
        """
        trace_id = f"GHOST-{uuid.uuid4().hex[:6]}"
        residue = {
            "trace_id": trace_id,
            "message": str(error),
            "context": error.context,
            "lacunon_charge": sum(lacunon_charges[-5:]) if lacunon_charges else 0.0,
            "torsion_residue": torsion_residue.tolist() if torsion_residue is not None else None,
        }
        self.ghost_traces.append(residue)
        # Use 'ghost_message' instead of 'message' to avoid LogRecord reserved field collision
        log_extra = {k: v for k, v in residue.items() if k != "message"}
        log_extra["ghost_message"] = residue["message"]
        logger.error(f"GhostTrace captured: {trace_id}", extra=log_extra)
        return trace_id

    def get_reseed_payload(
        self, ghost_trace_id: str, current_eta: float = 0.3, current_coherence_proxy: float = 100.0
    ) -> dict[str, Any] | None:
        """
        Create a re-seeding payload from a stored GhostTrace.

        Args:
            ghost_trace_id: ID of the trace to use
            current_eta: Current eta value for config adjustment
            current_coherence_proxy: Current coherence_proxy for config adjustment

        Returns:
            Re-seeding payload or None if not found
        """
        found_trace = next((t for t in self.ghost_traces if t["trace_id"] == ghost_trace_id), None)
        if found_trace:
            payload = {
                "trace_id": ghost_trace_id,
                "reseed_input_signal": f"GHOST_RESEED_CONTEXT: {found_trace['message']}",
                "reseed_lacunon_charge": found_trace["lacunon_charge"],
                "reseed_config_adjustments": {
                    "eta": current_eta,
                    "coherence_proxy": current_coherence_proxy,
                },
            }
            # Include torsion residue for Adelic Gluing
            if found_trace.get("torsion_residue") is not None:
                payload["reseed_torsion_residue"] = found_trace["torsion_residue"]
            return payload
        return None

    def get_latest(self) -> dict[str, Any] | None:
        """Get the most recent ghost trace."""
        return self.ghost_traces[-1] if self.ghost_traces else None

    def __len__(self) -> int:
        return len(self.ghost_traces)
