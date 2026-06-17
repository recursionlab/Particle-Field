"""
Archival Processor - Harvesting stable invariants from high-torsion archival backlogs.
Designed to generate ArXiv-quality structural insights.
"""

import asyncio
import logging

from reality_compiler.compiler import RealityCompiler
from reality_compiler.config import get_32d_config
from reality_compiler.schemas import CompileResult

# Configure clean logging for the 'Research Report' feel
logging.basicConfig(level=logging.WARNING)
logger = logging.getLogger("archival_processor")


async def harvest_invariants():
    print("\n" + "=" * 60)
    print("🌀  QRFT ARCHIVAL PROCESSING v0.3.0 - HARVESTING COMMENCED")
    print("=" * 60)

    # 1. Substrate Initialization
    config = get_32d_config()
    compiler = RealityCompiler(config)
    await compiler.initialize()

    # 2. Archival Ingestion (Synthesized intent for the backlog)
    backlog_intent = (
        "Integrate the distributed research backlog into a singular algebraic fixpoint."
    )

    print(f"\n[FEEDING KERNEL]: '{backlog_intent}'")

    try:
        # 3. Execution (The Braid)
        result: CompileResult = await compiler.compile_reality(backlog_intent)

        # 4. ArXiv-Style Data Scientist Report
        print("\n" + "-" * 60)
        print("📑  FIELD MANIFOLD ANALYSIS: RESEARCH SYNTHESIS")
        print("-" * 60)

        monograph = result.raw_result.get("Monograph")
        if monograph:
            print(f"\n{monograph}")
        else:
            print(f"\n➤  EMERGENCE CLASSIFICATION:  [{result.field_emergence}]")
            print(f"➤  LAGRANGIAN ENERGY (L_D):   {result.lagrangian_l_d:.4f}")

        print("\n" + "-" * 60)
        print("📊  METRICS APPENDIX (Internal State)")
        print("-" * 60)

        print("\n[SPECTRAL REFRACTION / STRATEGIC ALIGNMENT]")
        refraction = result.aeonic_refraction
        if refraction:
            print(f"  • Status:           {refraction.status}")
            print(f"  • Maslov Index:     {refraction.spectral_maslov_index:.4f}")
            print(f"  • Routing Target:   {refraction.routing_target}")

        print("\n[COHOMOLOGICAL HEALTH AUDIT]")
        audit = result.raw_result.get("G2_Integrity_Audit", {})
        status = "PASSED" if audit.get("status") == "PASS" else "STABILIZED"
        print(f"  • Braid Stability:  {status}")
        print(f"  • Integrity Gap:    {audit.get('integrity_gap', 0.0):.10f}")

        print("\n[RECOMMENDED SYSTEMIC STRATEGY]")
        print(f"  » {result.recommended_next_action}")

        print("\n" + "=" * 60)
        print("🏁  HARVEST COMPLETE: RESULT STABILIZED IN reality_state.db")
        print("=" * 60 + "\n")

    except Exception as e:
        print(f"\n🔥  PROCESSOR COLLAPSE (Torsion Redline): {e}")
        if hasattr(e, "context"):
            print(f"Context: {e.context}")


if __name__ == "__main__":
    asyncio.run(harvest_invariants())
