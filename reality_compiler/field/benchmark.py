"""
BenchmarkAgent - Ranks LLM outputs based on manifold stability and Zero Divisor status.
"""

from typing import Any

from reality_compiler.compiler import RealityCompiler
from reality_compiler.schemas import CompileResult


class BenchmarkAgent:
    """
    Ranks a set of candidate responses by their 'Topological Coherence'.
    Higher AIRSS scores and lower Reconstruction Gaps indicate stable reasoning.
    """

    def __init__(self, compiler: RealityCompiler | None = None):
        self.compiler = compiler or RealityCompiler()

    async def rank_responses(self, candidates: list[str]) -> list[dict[str, Any]]:
        """
        Evaluates each candidate and returns a list sorted by stability.
        """
        if not self.compiler._initialized:
            await self.compiler.initialize()

        evaluations = []
        for text in candidates:
            try:
                result: CompileResult = await self.compiler.compile_reality(text)
                score = result.still_whirl_airss * (1.0 - result.reconstruction_gap)

                evaluations.append({
                    "candidate": text[:100] + "...",
                    "stability_score": float(score),
                    "zero_divisor_status": result.aeonic_refraction.status if result.aeonic_refraction else "UNKNOWN",
                    "emergence": result.field_emergence,
                    "gap": result.reconstruction_gap
                })
            except Exception as e:
                evaluations.append({
                    "candidate": text[:100] + "...",
                    "stability_score": 0.0,
                    "error": str(e)
                })

        # Sort by stability score descending
        return sorted(evaluations, key=lambda x: x["stability_score"], reverse=True)

async def demo_ranking():
    agent = BenchmarkAgent()
    candidates = [
        "The sky is blue because of Rayleigh scattering.",
        "The sky is blue, but blue is just a neurological defect and actually the sky is void.",
        "Rayleigh scattering is a paradox where light folds into itself to create the illusion of blue."
    ]
    rankings = await agent.rank_responses(candidates)
    for i, r in enumerate(rankings):
        print(f"Rank {i+1}: Score {r['stability_score']:.4f} | {r['candidate']}")
