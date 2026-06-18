"""
RLTF Execution Engine - Finding the Global Optimum for the 32D Manifold.
"""

import logging
import asyncio
from pathlib import Path
from reality_compiler.trainer import ManifoldTrainer

async def run(): # Made async
    dataset_path = Path(r"D:\CODEX\Particle Field\archive\Dataset_Koriel.jsonl")
    
    print(f"🚀 Substrate Shift Initiated: Loading {dataset_path.name}...")
    trainer = ManifoldTrainer.from_jsonl(dataset_path)
    
    print(f"📊 Dataset Size: {len(trainer.training_data)} signals.")
    print("🌀 Calibrating 32D Trigintaduonion Manifold via RLTF...") # Run 100 trials to find the ground state of the meta-parameters
    
    # Run 100 trials to find the ground state of the meta-parameters
    best_params = await trainer.run_study(n_trials=100) # Await the async method

if __name__ == "__main__":
    asyncio.run(run()) # Use asyncio.run to execute the async main function