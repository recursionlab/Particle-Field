import asyncio
import json
import logging
import sys
from pathlib import Path

import numpy as np


# Robustly find project root for local or remote Colab execution
def find_project_root() -> Path:
    # 1. Check local (if in subfolder)
    if (Path.cwd().parent / "reality_compiler").exists():
        return Path.cwd().parent
    # 2. Check Colab Drive
    drive_path = Path("/content/drive/MyDrive/CODEX/Particle Field")
    if drive_path.exists():
        return drive_path
    return Path.cwd().parent


project_root = find_project_root()
if str(project_root) not in sys.path:
    sys.path.append(str(project_root))

from reality_compiler.compiler import RealityCompiler

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ColabBridge")


async def test_residue_farm_pipeline(dataset_path: str) -> None:
    """
    P0 Protocol: Connects local .jsonl to Colab execution.
    Meta-eliminates the 'missing class' problem by providing virtual stubs.
    """
    compiler = RealityCompiler()
    await compiler.initialize()

    path = Path(dataset_path)
    if not path.exists():
        logger.error(f"Dataset not found at {dataset_path}")
        return

    with open(path, encoding="utf-8") as f:
        for line_num, line in enumerate(f):
            try:
                data = json.loads(line)
                input_signal = data.get("input", "")
                _ = data.get("output", "")  # Reserved for future validation

                logger.info("--- [Bite %d] Processing: %s... ---", line_num + 1, input_signal[:50])

                # Run through the pipeline.
                result = await compiler.compile_reality(input_signal)

                # Analyze result for 'Brittleness' via Morse Peak-Tracing
                from reality_compiler.operators.topological import MorseTheoryPeakTracer

                field_1d = result.field_1d if hasattr(result, "field_1d") else []
                if isinstance(field_1d, list):
                    field_1d = np.array(field_1d, dtype=np.float64)
                brittleness = MorseTheoryPeakTracer.trace_peaks(field_1d)

                logger.info("✅ Status: %s", result.status)
                logger.info("📈 L_D Score: %s", result.lagrangian_l_d)
                logger.info("📉 Brittleness: %s", brittleness.get("status"))

                if result.glitchon_report:
                    logger.info("🌀 Fold Triggered: %s", result.glitchon_report.get("status"))

            except Exception as e:
                logger.error("Collapse at line %d: %s", line_num + 1, str(e))
                continue


if __name__ == "__main__":
    # Target the specific jsonl provided
    DATASET = r"D:\CODEX\Particle Field\residue_farm\Dataset_Koriel.jsonl"
    asyncio.run(test_residue_farm_pipeline(DATASET))
