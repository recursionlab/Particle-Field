#!/usr/bin/env python3
"""
RealityCompiler Transcript Runner
Usage: python run_transcript.py <transcript.txt>
"""

import asyncio
import json
import sys
from pathlib import Path

from reality_compiler.compiler import RealityCompiler
from reality_compiler.config import get_32d_config


async def main():
    if len(sys.argv) < 2:
        print("Usage: python run_transcript.py <transcript.txt>")
        sys.exit(1)

    transcript_path = Path(sys.argv[1])
    if not transcript_path.exists():
        print(f"Error: {transcript_path} not found")
        sys.exit(1)

    transcript = transcript_path.read_text(encoding="utf-8")
    print(f"Loaded transcript: {transcript_path.name} ({len(transcript)} chars)")

    # Ensure data directory exists before state store init
    Path("data").mkdir(parents=True, exist_ok=True)

    compiler = RealityCompiler(get_32d_config())
    await compiler.initialize()

    print("Compiling...")
    result = await compiler.compile_reality(transcript)

    # Save full result
    output_path = transcript_path.with_suffix(".result.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "run_id": result.run_id,
                "anchor_id": result.anchor_id,
                "lagrangian_l_d": result.lagrangian_l_d,
                "reconstruction_gap": result.reconstruction_gap,
                "semantic_curvature_kappa": result.semantic_curvature_kappa,
                "field_emergence": result.field_emergence,
                "still_whirl_airss": result.still_whirl_airss,
                "confidence_score": result.confidence_score,
                "main_contradiction": result.main_contradiction,
                "uncertainty": result.uncertainty,
                "summary": result.summary,
                "evidence": result.evidence,
                "recommended_next_action": result.recommended_next_action,
                "routing_target": result.routing_target,
                "routing_alignment_scores": result.routing_alignment_scores,
                "semantic_photons": [
                    {
                        "token": p.token,
                        "operator": p.operator_label,
                        "logic": p.functional_logic,
                        "axis": p.axis,
                        "charge": p.charge,
                    }
                    for p in result.semantic_photons
                ]
                if result.semantic_photons
                else [],
            },
            f,
            indent=2,
        )

    print(f"\nResult saved to: {output_path}")
    print("\n=== SUMMARY ===")
    print(f"Contradiction: {result.main_contradiction}")
    print(f"Lagrangian: {result.lagrangian_l_d:.4f}")
    print(f"Gap: {result.reconstruction_gap:.4f}")
    print(f"Curvature: {result.semantic_curvature_kappa:.4f}")
    print(f"Field Emergence: {result.field_emergence}")
    print(f"AIRSS: {result.still_whirl_airss:.4f}")
    print(f"Confidence: {result.confidence_score:.4f}")
    print(f"Summary: {result.summary}")


if __name__ == "__main__":
    asyncio.run(main())
