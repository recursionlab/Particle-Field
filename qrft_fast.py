#!/usr/bin/env python3
"""
QRFT Fast - Real-time phase tracking for chat interfaces
Single-pass, O(1) updates, no heavy computation
"""

import numpy as np

# Pre-computed phase signatures for common concepts
PHASE_SIGNATURES = {
    "drake": 0.3,
    "alien": 0.8,
    "civilization": 0.8,
    "silent": 0.1,
    "empty": 0.1,
    "paradox": 0.2,
    "simulation": 0.35,
    "filter": 1.2,
    "rare": 2.5,
    "exist": 0.5,
    "not_exist": 2.0,
}


class FastPhaseTracker:
    """O(1) phase tracking for real-time chat."""

    def __init__(self):
        self.concept_phases: dict[str, float] = {}
        self.tension_cache: dict[tuple[str, str], float] = {}
        self.total_tension = 0.0

    def update_concept(self, text: str) -> float:
        """Fast phase update - O(1) lookup."""
        text_lower = text.lower()

        # Find best matching phase signature
        best_phase = 0.5  # default
        best_match = ""

        for keyword, phase in PHASE_SIGNATURES.items():
            if keyword in text_lower and len(keyword) > len(best_match):
                best_phase = phase
                best_match = keyword

        # Cache the phase for this text
        text_hash = str(hash(text_lower[:50]))
        self.concept_phases[text_hash] = best_phase

        return best_phase

    def compute_tension(self, text1: str, text2: str) -> float:
        """Fast tension between two texts - O(1)."""
        hash1 = str(hash(text1.lower()[:50]))
        hash2 = str(hash(text2.lower()[:50]))

        phase1 = self.concept_phases.get(hash1, 0.5)
        phase2 = self.concept_phases.get(hash2, 0.5)

        # Tension = phase difference (normalized)
        diff = abs(phase1 - phase2)
        tension = min(diff / np.pi, 1.0 - diff / np.pi)

        # Cache it
        key = (hash1, hash2)
        self.tension_cache[key] = tension
        self.total_tension += tension

        return tension

    def get_coherence(self, texts: list[str]) -> float:
        """Fast coherence score - O(n)."""
        if len(texts) < 2:
            return 1.0

        phases = [self.concept_phases.get(str(hash(t.lower()[:50])), 0.5) for t in texts]
        variance = np.var(phases)
        return float(1.0 / (1.0 + variance))

    def reset(self):
        """Clear state for new conversation."""
        self.concept_phases.clear()
        self.tension_cache.clear()
        self.total_tension = 0.0


# Example: Real-time chat integration
def demo_fast_tracking():
    tracker = FastPhaseTracker()

    # Simulate chat messages
    messages = [
        "Drake equation predicts millions of civilizations",
        "But the universe is completely silent",
        "Maybe it's a simulation that skips unnecessary processing",
        "Or maybe there's a great filter that destroys civilizations",
    ]


    for msg in messages:
        tracker.update_concept(msg)

    # Check tensions
    tensions = []
    for i, msg1 in enumerate(messages):
        for msg2 in messages[i + 1 :]:
            t = tracker.compute_tension(msg1, msg2)
            if t > 0.1:  # Only show significant tensions
                tensions.append((msg1[:30], msg2[:30], t))

    for _msg1, _msg2, _t in sorted(tensions, key=lambda x: -x[2])[:3]:
        pass



if __name__ == "__main__":
    demo_fast_tracking()
