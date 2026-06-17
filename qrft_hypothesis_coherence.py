#!/usr/bin/env python3
"""
QRFT Hypothesis Coherence Competition
Shows how different explanations compete in phase space
"""

import sys
from pathlib import Path

import numpy as np

# Ensure package discovery from research/
sys.path.append(str(Path(__file__).resolve().parent.parent))

from research.qrft_phase_field import PhaseState, QRFTPhaseFieldEngine

from reality_compiler.serialization import save_json

# Transcript with explicit hypothesis mentions
transcript = """In 1961, a radio astronomer named Frank Drake wrote an equation predicting how many alien civilizations we should see in deep space. For those interested in aliens, this equation would become world famous. Because what it predicts is insane and may prove something far more interesting than whether or not aliens exist. There are seven variables to Drake's equation. The rate of star formation, the fraction of stars with planets, the fraction of planets that can host life, the fraction where life actually develops, the fraction where life becomes intelligent, the fraction where intelligence builds detectable technology, and how long that technology stays on the air. Multiplied together, the result is a single number. The number of detectable civilizations that should exist in our galaxy right now.
Given how vast space is, even the most conservative calculations deliver a number that is staggeringly large. Many physicists say we should see millions of civilizations just in our galaxy. But we don't. Our galaxy and the universe at large is silent. Our galaxy should be teameming with life according to this equation. But instead, with the exception of us, it seems to be completely empty. That contradiction is known as the Fermy paradox. Many people have put forward explanations as to why it exists, but I'm going to make the case that the answer that fits the data the best is that the universe behaves exactly like a simulation. The reason the cosmos is silent. The reason we can be relatively certain aliens don't exist or they only exist when we're interacting with them is because the simulation does not process anything it doesn't have to. Now, I know that is a wild claim, so I'm going to walk you through the evidence and build my argument brick by brick so you can"""

# Explicit hypothesis markers
hypotheses = {
    "simulation": {
        "keywords": ["simulation", "process", "doesn't have to", "cosmos is silent"],
        "vector": np.array([0.6, 0.2, 0.5, 0.6]),
        "phase_bias": 0.3,  # Prefer this phase
        "description": "Universe is simulated",
    },
    "great_filter": {
        "keywords": ["filter", "extinction", "die out", "destroy themselves"],
        "vector": np.array([0.8, -0.5, 0.7, 0.3]),
        "phase_bias": 1.2,
        "description": "Civilizations self-destruct",
    },
    "rare_earth": {
        "keywords": ["rare", "special", "unique", "earth-like"],
        "vector": np.array([0.4, 0.3, 0.3, 0.7]),
        "phase_bias": 2.5,
        "description": "Earth conditions are rare",
    },
}

full_text_map = {}


def transcript_to_coherence_state(text: str) -> PhaseState:
    """Extract concepts with hypothesis phase biases."""
    sentences = [s.strip() for s in text.split(".") if s.strip()]
    concepts = {}
    relations = []

    base_vectors = {
        "drake": np.array([0.3, 0.5, 0.4, 0.8]),
        "alien": np.array([0.8, -0.3, 0.7, 0.2]),
        "silent": np.array([0.9, -0.8, 0.3, 0.1]),
        "paradox": np.array([0.95, -0.9, 0.2, 0.05]),
    }

    for i, sent in enumerate(sentences[:20]):
        vec = np.array([0.5, 0.0, 0.5, 0.5])
        lower_sent = sent.lower()
        phase_bias = 0.0

        # Check hypothesis assignment
        for _hyp_name, hyp_data in hypotheses.items():
            if any(kw in lower_sent for kw in hyp_data["keywords"]):
                vec = hyp_data["vector"].copy()
                phase_bias = hyp_data["phase_bias"]
                break

        if "drake" in lower_sent:
            vec = base_vectors["drake"]
        elif "alien" in lower_sent or "civilization" in lower_sent:
            vec = base_vectors["alien"]
        elif "silent" in lower_sent or "empty" in lower_sent:
            vec = base_vectors["silent"]
        elif "paradox" in lower_sent:
            vec = base_vectors["paradox"]

        concepts[f"c{i}"] = {
            "id": f"c{i}",
            "label": sent[:40] + "...",
            "node_type": "concept",
            "vector": vec,
            "negated": False,
            "phase": phase_bias,  # Initialize with hypothesis bias
        }
        full_text_map[f"c{i}"] = lower_sent

    # Add contradiction edges
    for id_a, _c_a in concepts.items():
        for id_b, _c_b in concepts.items():
            if id_a >= id_b:
                continue
            text_a = full_text_map.get(id_a, "")
            text_b = full_text_map.get(id_b, "")

            has_drakelike = "drake" in text_a or "civilization" in text_a or "alien" in text_a
            has_silentlike = "silent" in text_b or "empty" in text_b or "paradox" in text_b

            if has_drakelike and has_silentlike:
                relations.append(
                    {
                        "source": id_a,
                        "target": id_b,
                        "edge_type": "contradicts",
                        "tension": 0.0,
                        "phase_offset": 0.0,
                        "frequency": 0.5,
                    }
                )

    return {
        "concepts": concepts,
        "relations": relations,
        "entropy": 0.5,
        "curvature": 0.5,
        "stability": 0.5,
        "step": 0,
        "phase_field_energy": {},
    }


def compute_hypothesis_coherence(state: PhaseState) -> dict[str, float]:
    """Compute coherence score for each hypothesis cluster."""
    coherence = {}
    for hyp_name, hyp_data in hypotheses.items():
        phases = []
        for cid, c in state["concepts"].items():
            text = full_text_map.get(cid, "")
            if any(kw in text for kw in hyp_data["keywords"]):
                phases.append(c["phase"])

        if phases:
            # Coherence = how close phases are to each other
            np.mean(phases)
            variance = np.var(phases)
            coherence[hyp_name] = float(1.0 / (1.0 + variance))  # Higher = more coherent

    return coherence


# Run analysis

initial_state = transcript_to_coherence_state(transcript)

particle_db = [
    {
        "id": f"p{i}",
        "symbol": f"P{i}",
        "category": "semantic",
        "vector": np.array([0.5, 0.0, 0.5, 0.5]),
        "torsion": 0.5,
        "alignment": 0.0,
        "entropy": 0.5,
        "stability": 0.5,
    }
    for i in range(10)
]

engine = QRFTPhaseFieldEngine(particle_db)
final_state = engine.run(initial_state, max_iters=50)


# Compute hypothesis coherence
coherence = compute_hypothesis_coherence(final_state)
for _hyp_name, _score in coherence.items():
    pass

# Determine winner
winner = max(coherence.items(), key=lambda x: x[1]) if coherence else ("none", 0)

# Save results
results = {
    "analysis_type": "hypothesis_coherence_competition",
    "absolute_activity": float(final_state["phase_field_energy"]["absolute_activity"]),
    "hypothesis_coherence": coherence,
    "winner": winner[0],
    "winner_score": float(winner[1]),
    "phase_dynamics": {cid: float(c["phase"]) for cid, c in final_state["concepts"].items()},
}

save_json("qrft_hypothesis_coherence.json", results, indent=2)
