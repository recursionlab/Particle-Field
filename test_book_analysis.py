#!/usr/bin/env python3
"""
Test QRFT on the Fermi Paradox transcript
"""

import sys
from pathlib import Path

import numpy as np

# Ensure package discovery from research/
sys.path.append(str(Path(__file__).resolve().parent.parent))

from qrft_interface import QRFTComputationalEngine, SemanticState, discretize_state, l2_distance
from reality_compiler.serialization import save_json

# The transcript
transcript = """In 1961, a radio astronomer named Frank Drake wrote an equation predicting how many alien civilizations we should see in deep space. For those interested in aliens, this equation would become world famous. Because what it predicts is insane and may prove something far more interesting than whether or not aliens exist. There are seven variables to Drake's equation. The rate of star formation, the fraction of stars with planets, the fraction of planets that can host life, the fraction where life actually develops, the fraction where life becomes intelligent, the fraction where intelligence builds detectable technology, and how long that technology stays on the air. Multiplied together, the result is a single number. The number of detectable civilizations that should exist in our galaxy right now.
Given how vast space is, even the most conservative calculations deliver a number that is staggeringly large. Many physicists say we should see millions of civilizations just in our galaxy. But we don't. Our galaxy and the universe at large is silent. Our galaxy should be teameming with life according to this equation. But instead, with the exception of us, it seems to be completely empty. That contradiction is known as the Fermy paradox. Many people have put forward explanations as to why it exists, but I'm going to make the case that the answer that fits the data the best is that the universe behaves exactly like a simulation. The reason the cosmos is silent. The reason we can be relatively certain aliens don't exist or they only exist when we're interacting with them is because the simulation does not process anything it doesn't have to. Now, I know that is a wild claim, so I'm going to walk you through the evidence and build my argument brick by brick so you can"""

# Store full text mapping separately
full_text_map = {}


def transcript_to_concepts(text: str) -> SemanticState:
    """Split transcript into concepts (sentences as concepts)"""
    global full_text_map
    sentences = [s.strip() for s in text.split(".") if s.strip()]
    concepts = {}

    # Key themes get specific vectors
    theme_vectors = {
        "drake": np.array([0.3, 0.5, 0.4, 0.8]),  # Drake equation - moderate entropy, stable
        "alien": np.array([0.8, -0.3, 0.7, 0.2]),  # Alien civilizations - high torsion
        "silent": np.array([0.9, -0.8, 0.3, 0.1]),  # Silence - high torsion, low stability
        "simulation": np.array([0.6, 0.2, 0.5, 0.6]),  # Simulation hypothesis - moderate
        "contradiction": np.array([0.95, -0.9, 0.2, 0.05]),  # Contradiction - Glitchon-like
    }

    for i, sent in enumerate(sentences[:15]):
        # Assign vector based on content
        vec = np.array([0.5, 0.0, 0.5, 0.5])  # Default
        lower_sent = sent.lower()

        if "drake" in lower_sent:
            vec = theme_vectors["drake"]
        elif "alien" in lower_sent or "civilization" in lower_sent:
            vec = theme_vectors["alien"]
        elif "silent" in lower_sent or "empty" in lower_sent:
            vec = theme_vectors["silent"]
        elif "simulation" in lower_sent:
            vec = theme_vectors["simulation"]
        elif "contradiction" in lower_sent or "paradox" in lower_sent:
            vec = theme_vectors["contradiction"]

        concepts[f"c{i}"] = {
            "id": f"c{i}",
            "label": sent[:40] + "...",
            "node_type": "concept",
            "vector": vec,
            "negated": False,
        }
        full_text_map[f"c{i}"] = lower_sent

    return {
        "concepts": concepts,
        "relations": [],
        "entropy": 0.0,
        "curvature": 0.0,
        "stability": 1.0,
        "step": 0,
    }


def add_contradiction_edges(state: SemanticState) -> SemanticState:
    """Add explicit contradiction edges based on semantic analysis"""
    relations = list(state["relations"])

    # Find concepts that contradict each other
    for i, (id_a, c_a) in enumerate(state["concepts"].items()):
        for id_b, c_b in list(state["concepts"].items())[i + 1 :]:
            # Check for Drake equation vs silence contradiction
            text_a = full_text_map.get(id_a, c_a["label"]).lower()
            text_b = full_text_map.get(id_b, c_b["label"]).lower()

            # Drake equation predicts life vs observed silence
            has_drakelike = "drake" in text_a or "civilization" in text_a or "alien" in text_a
            has_silentlike = "silent" in text_b or "empty" in text_b or "paradox" in text_b

            if (
                has_drakelike
                and has_silentlike
                or ("drake" in text_b or "civilization" in text_b or "alien" in text_b)
                and ("silent" in text_a or "empty" in text_a or "paradox" in text_a)
            ):
                relations.append(
                    {
                        "source": id_a,
                        "target": id_b,
                        "edge_type": "contradicts",
                        "weight": l2_distance(c_a["vector"], c_b["vector"]),
                    }
                )

    return {**state, "relations": relations}


# Run analysis

initial_state = transcript_to_concepts(transcript)

# Add contradiction edges
state_with_contradictions = add_contradiction_edges(initial_state)

# Initialize engine with particle database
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

engine = QRFTComputationalEngine(particle_db)

# Run OFTM flow
final_state = engine.run(state_with_contradictions, max_iters=30)


# Show contradiction tension
contradictions = [r for r in final_state["relations"] if r["edge_type"] == "contradicts"]
if contradictions:
    sorted_contr = sorted(contradictions, key=lambda r: r["weight"], reverse=True)[:5]
    for r in sorted_contr:
        src = full_text_map.get(r["source"], "unknown")[:50]
        tgt = full_text_map.get(r["target"], "unknown")[:50]

# Classify to particles
particle_labels = discretize_state(final_state, particle_db)
for _cid, _pid in list(particle_labels.items())[:5]:
    pass

# Save results to JSON for external analysis

results = {
    "transcript": transcript[:200] + "...",
    "initial_concepts": len(initial_state["concepts"]),
    "contradiction_edges": sum(
        1 for r in state_with_contradictions["relations"] if r["edge_type"] == "contradicts"
    ),
    "final_concepts": len(final_state["concepts"]),
    "final_relations": len(final_state["relations"]),
    "entropy": final_state["entropy"],
    "curvature": final_state["curvature"],
    "stability": final_state["stability"],
    "contradictions": [
        {
            "source": full_text_map.get(r["source"], "unknown")[:80],
            "target": full_text_map.get(r["target"], "unknown")[:80],
            "tension": r["weight"],
        }
        for r in sorted(contradictions, key=lambda r: r["weight"], reverse=True)[:10]
    ],
    "particle_classification": dict(particle_labels),
}

save_json("qrft_fermi_analysis.json", results, indent=2)
