#!/usr/bin/env python3
"""
QRFT Multi-Hypothesis Phase Field Analysis
Models competing explanations for the Fermi Paradox as oscillating phases
"""

import sys
from pathlib import Path

import numpy as np

# Ensure package discovery from research/
sys.path.append(str(Path(__file__).resolve().parent.parent))

from research.qrft_phase_field import PhaseState, QRFTPhaseFieldEngine

from reality_compiler.serialization import save_json

# Extended transcript with multiple hypotheses
transcript = """In 1961, a radio astronomer named Frank Drake wrote an equation predicting how many alien civilizations we should see in deep space. For those interested in aliens, this equation would become world famous. Because what it predicts is insane and may prove something far more interesting than whether or not aliens exist. There are seven variables to Drake's equation. The rate of star formation, the fraction of stars with planets, the fraction of planets that can host life, the fraction where life actually develops, the fraction where life becomes intelligent, the fraction where intelligence builds detectable technology, and how long that technology stays on the air. Multiplied together, the result is a single number. The number of detectable civilizations that should exist in our galaxy right now.
Given how vast space is, even the most conservative calculations deliver a number that is staggeringly large. Many physicists say we should see millions of civilizations just in our galaxy. But we don't. Our galaxy and the universe at large is silent. Our galaxy should be teameming with life according to this equation. But instead, with the exception of us, it seems to be completely empty. That contradiction is known as the Fermy paradox. Many people have put forward explanations as to why it exists, but I'm going to make the case that the answer that fits the data the best is that the universe behaves exactly like a simulation. The reason the cosmos is silent. The reason we can be relatively certain aliens don't exist or they only exist when we're interacting with them is because the simulation does not process anything it doesn't have to. Now, I know that is a wild claim, so I'm going to walk you through the evidence and build my argument brick by brick so you can"""

# Multiple hypotheses with different phase signatures
hypotheses = {
    "simulation": {
        "keywords": ["simulation", "process", "doesn't have to"],
        "vector": np.array([0.6, 0.2, 0.5, 0.6]),  # moderate entropy, stable
        "description": "Universe is simulated - skips unnecessary computation",
    },
    "great_filter": {
        "keywords": ["filter", "extinction", "die out"],
        "vector": np.array([0.8, -0.5, 0.7, 0.3]),  # high torsion, moderate stability
        "description": "Civilizations destroy themselves before going interstellar",
    },
    "rare_earth": {
        "keywords": ["rare", "special", "unique"],
        "vector": np.array([0.4, 0.3, 0.3, 0.7]),  # low entropy, stable
        "description": "Earth-like conditions are extremely rare",
    },
    "zoo_hypothesis": {
        "keywords": ["zoo", "observe", "deliberately"],
        "vector": np.array([0.5, 0.0, 0.4, 0.5]),  # moderate, neutral
        "description": "Aliens avoid contact intentionally",
    },
}

full_text_map = {}


def transcript_to_multi_hypothesis_state(text: str) -> PhaseState:
    """Extract concepts and tag them with hypothesis phases."""
    sentences = [s.strip() for s in text.split(".") if s.strip()]
    concepts = {}
    relations = []

    # Base vectors for core concepts
    base_vectors = {
        "drake": np.array([0.3, 0.5, 0.4, 0.8]),
        "alien": np.array([0.8, -0.3, 0.7, 0.2]),
        "silent": np.array([0.9, -0.8, 0.3, 0.1]),
        "paradox": np.array([0.95, -0.9, 0.2, 0.05]),
    }

    # Assign concepts to hypotheses
    hypothesis_assignments = {}

    for i, sent in enumerate(sentences[:20]):
        vec = np.array([0.5, 0.0, 0.5, 0.5])
        lower_sent = sent.lower()

        # Check which hypothesis this sentence belongs to
        assigned_hyp = None
        for hyp_name, hyp_data in hypotheses.items():
            if any(kw in lower_sent for kw in hyp_data["keywords"]):
                assigned_hyp = hyp_name
                vec = hyp_data["vector"].copy()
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
            "phase": 0.0,
        }
        full_text_map[f"c{i}"] = lower_sent
        if assigned_hyp:
            hypothesis_assignments[f"c{i}"] = assigned_hyp

    # Add contradiction edges between core concepts and silence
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


# Run analysis

initial_state = transcript_to_multi_hypothesis_state(transcript)

# Initialize engine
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

# Run phase flow
final_state = engine.run(initial_state, max_iters=50)


# Show hypothesis phase clustering
hyp_phases = {}
for cid, c in final_state["concepts"].items():
    text = full_text_map.get(cid, "")
    for hyp_name, hyp_data in hypotheses.items():
        if any(kw in text for kw in hyp_data["keywords"]):
            if hyp_name not in hyp_phases:
                hyp_phases[hyp_name] = []
            hyp_phases[hyp_name].append(c["phase"])

for _hyp_name, phases in hyp_phases.items():
    avg_phase = np.mean(phases) if phases else 0

# Show contradiction tensions
contradictions = [r for r in final_state["relations"] if r["edge_type"] == "contradicts"]
if contradictions:
    sorted_contr = sorted(contradictions, key=lambda r: r["tension"], reverse=True)[:5]
    for r in sorted_contr:
        src = full_text_map.get(r["source"], "unknown")[:40]
        tgt = full_text_map.get(r["target"], "unknown")[:40]

# Save results
results = {
    "analysis_type": "multi_hypothesis_phase_field",
    "transcript": transcript[:200] + "...",
    "hypotheses_detected": list(hyp_phases.keys()),
    "phase_clustering": {k: float(np.mean(v)) for k, v in hyp_phases.items()},
    "absolute_activity": float(final_state["phase_field_energy"]["absolute_activity"]),
    "net_cancellation": float(final_state["phase_field_energy"]["net_cancellation"]),
    "is_quiescent": bool(final_state["phase_field_energy"]["is_quiescent"]),
    "contradictions": [
        {
            "source": full_text_map.get(r["source"], "unknown")[:80],
            "target": full_text_map.get(r["target"], "unknown")[:80],
            "tension": float(r["tension"]),
            "phase_offset": float(r["phase_offset"]),
        }
        for r in sorted(contradictions, key=lambda r: r["tension"], reverse=True)[:10]
    ],
}

save_json("qrft_multi_hypothesis_analysis.json", results, indent=2)
