"""
Manifold Optimization Trainer - RLTF (Reinforcement Learning from Topological Feedback).
Optimizes Meta-Parameters to stabilize the manifold across symbolic datasets.
"""

from __future__ import annotations

import asyncio
import logging
import json
from pathlib import Path
import yaml
from typing import TYPE_CHECKING, Any, Dict

try:
    import optuna
except ImportError:
    optuna = None

from reality_compiler.config import RealityCompilerConfig
if TYPE_CHECKING:
    from reality_compiler.compiler import RealityCompiler
    from reality_compiler.schemas import CompileResult

logger = logging.getLogger("reality_compiler.optimization")

class ManifoldTrainer:
    """
    Optimizes the RealityCompiler manifold to reach Zero Divisor status 
    efficiently across a corpus of symbolic signals.
    """

    def __init__(self, training_data: list[str]):
        self.training_data = training_data
        if optuna is None:
            raise ImportError(
                "Optuna is required for ManifoldTrainer. Install via 'pip install optuna'."
            )

    @classmethod
    def from_jsonl(cls, file_path: str | Path) -> "ManifoldTrainer":
        """Loads high-entropy training data from a .jsonl file."""
        data = []
        with open(file_path, "r", encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                try:
                    item = json.loads(line)
                    data.append(item.get("input", ""))
                except (json.JSONDecodeError, KeyError):
                    continue
        return cls(data)

    async def objective(self, trial: optuna.Trial) -> float:
        """
        Optuna objective function: minimizes the aggregate Reconstruction Gap.
        """
        # Local import to break circular dependency with compiler.py
        from reality_compiler.schemas import CompileResult
        from reality_compiler.compiler import RealityCompiler

        # Suggest Meta-Parameters within the v_arc_limits defined in settings.yaml
        config = RealityCompilerConfig(
            alpha_val=trial.suggest_float("alpha", 0.01, 0.5),
            beta_val=trial.suggest_float("beta", 0.1, 1.0),
            gamma_val=trial.suggest_float("gamma", 0.1, 1.5),
            theta_val=trial.suggest_float("theta", 0.1, 2.0),
            eta_val=trial.suggest_float("eta", 0.01, 1.0),
            coherence_proxy=trial.suggest_float("coherence", 10.0, 500.0),
            bulk_size=32,  # Force 32D Trigintaduonion regime
        )

        compiler = RealityCompiler(config)
        await compiler.initialize()

        total_gap = 0.0
        total_stability = 0.0

        for signal in self.training_data:
            try:
                result: CompileResult = await compiler.compile_reality(signal)
                # Loss calculation: minimize gap, maximize stability (AIRSS)
                total_gap += result.reconstruction_gap
                total_stability += result.still_whirl_airss
            except Exception:
                # Structural collapse adds a heavy penalty to the trial
                total_gap += 10.0

        # Normalize loss: Lower is better
        avg_gap = total_gap / len(self.training_data)
        avg_stability = total_stability / len(self.training_data)

        # Return a composite metric (Topological Stress)
        return float(avg_gap - (avg_stability * 0.5))

    async def run_study(self, n_trials: int = 100):
        """Executes the optimization study."""
        study = optuna.create_study(direction="minimize")

        # Use tqdm for a progress bar
        for _ in tqdm(range(n_trials), desc="Optimizing Manifold"):
            trial = study.ask()
            try:
                value = await self.objective(trial)
                study.tell(trial, value)
            except Exception as e:
                # Handle exceptions during trial, e.g., if a compilation fails
                logger.error(f"Trial {trial.number} failed: {e}")
                study.tell(trial, float('inf')) # Penalize failed trials
        print("\n" + "=" * 30)
        print("🏆 OPTIMIZATION COMPLETE")
        print(f"Best Params: {study.best_params}")
        print(f"Minimal Stress: {study.best_value:.4f}")
        print("=" * 30)
        best_params = study.best_params
        self._update_settings_file(best_params)
        return best_params

    def _update_settings_file(self, best_params: Dict[str, float]):
        """Automatically updates settings.yaml with optimized meta-parameters."""
        settings_path = Path("settings.yaml")
        if not settings_path.exists():
            return
            
        with open(settings_path, "r") as f:
            config = yaml.safe_load(f)
            
        # Update the 32D manifold limits with the new Global Optimum
        if "v_arc_limits" in config and "dim_32" in config["v_arc_limits"]:
            config["v_arc_limits"]["dim_32"]["alpha_val"] = best_params.get("alpha", 0.05)
            config["v_arc_limits"]["dim_32"]["beta_val"] = best_params.get("beta", 0.7)
            config["v_arc_limits"]["dim_32"]["eta_val"] = best_params.get("eta", 0.3)
            
        with open(settings_path, "w") as f:
            yaml.safe_dump(config, f, default_flow_style=False)
        logger.info("Autopoietic Update: settings.yaml synchronized with Global Optimum.")

def get_colab_ready_script():
    """Template for the first cell in Google Colab."""
    return """
# 1. Install dependencies
!pip install numpy pydantic psutil optuna sqlalchemy

# 2. Clone and Install RealityCompiler (Replace with your repo path)
!git clone https://github.com/your-repo/reality-compiler.git
%cd reality-compiler
!pip install -e .

# 3. Run Optimization
from reality_compiler.optimization.trainer import ManifoldTrainer

data = ["signal one", "paradox loop", "infinite recursion", "stable fixpoint"]
trainer = ManifoldTrainer(data)
best_params = trainer.run_study(n_trials=50)

# 4. Deploy Best Model
"""
