"""
QRFT Live Hook

A small command-line bridge for using QRFT/MRCOS inside an active chat.

Usage:
  python qrft_live.py --message "Your question here"
  type "Your question here" | python qrft_live.py
  python qrft_live.py --reset

The script keeps a lightweight conversation state in qrft_live_state.json and
prints a QRFT hook block that can be pasted into any AI chat.
"""

from __future__ import annotations

import argparse
import asyncio
import sys
import uuid
from pathlib import Path

# Ensure package discovery if not installed in editable mode
sys.path.append(str(Path(__file__).resolve().parent.parent))

import re
from dataclasses import dataclass, field
from pathlib import Path

from reality_compiler.compiler import RealityCompiler
from reality_compiler.config import RealityCompilerConfig
from reality_compiler.schemas import CompileResult
from reality_compiler.serialization import dumps_json, load_json, save_json

DEFAULT_STATE_FILE = Path("qrft_live_state.json")
DEFAULT_MAX_HISTORY = 12
TOKEN_RE = re.compile(r"[a-z0-9]+", re.IGNORECASE)


def tokenize(text: str) -> list[str]:
    return TOKEN_RE.findall(text.lower())


@dataclass
class LiveState:
    turns: list[dict] = field(default_factory=list)
    total_tension: float = 0.0

    @classmethod
    def load(cls, path: Path) -> LiveState:
        if not path.exists():
            return cls()
        try:
            raw = load_json(path)
            return cls(
                turns=raw.get("turns", []),
                total_tension=float(raw.get("total_tension", 0.0)),
            )
        except Exception:
            return cls()

    def save(self, path: Path) -> None:
        save_json(
            path,
            {"turns": self.turns, "total_tension": self.total_tension},
            indent=2,
        )


async def analyze_turn(state: LiveState, message: str, max_history: int) -> CompileResult:
    tokens = tokenize(message)
    previous = state.turns[-1] if state.turns else None
    previous_tokens = previous.get("tokens", []) if previous else []

    # Initialize RealityCompiler for actual analysis
    config = RealityCompilerConfig(db_path=":memory:")  # Use in-memory DB for live hook
    compiler = RealityCompiler(config)
    await compiler.initialize()

    # Compile the message using the full RealityCompiler pipeline
    # This will provide actual Lagrangian, particles, etc.
    try:
        compile_result = await compiler.compile_reality(message)
        rc_lagrangian = compile_result.lagrangian_l_d
        rc_particles = {p.name: p.score for p in compile_result.particles}
        rc_dominant_particle = compile_result.dominant_particle
        rc_trajectory = compile_result.trajectory
        rc_next_move = compile_result.next_move
        # Fallback values for metrics not directly in CompileResult
        delta_psi = compile_result.confidence_score
        delta_xi = abs(
            compile_result.lagrangian_l_d
            - (float(previous.get("recursion_depth", 0.0)) if previous else 0.0)
        )
        contradiction_cost = (
            compile_result.glitchon_report.get("l_d_score", 0.0)
            if compile_result.glitchon_report
            else 0.0
        )
        rc_confidence = compile_result.confidence_score
    except Exception as e:
        # Fallback to symbolic analysis if RC fails
        print(
            f"Warning: RealityCompiler failed ({e}). Falling back to symbolic analysis.",
            file=sys.stderr,
        )
        rc_lagrangian = 0.0
        rc_particles = {}
        rc_dominant_particle = "Neutral field"
        rc_trajectory = "Fallback: Compiler error"
        rc_next_move = "Investigate compiler logs."
        rc_confidence = 0.0
        # Initialize fallback values for metrics
        delta_psi = 0.0
        delta_xi = 0.0
        contradiction_cost = 0.0

    turn_number = len(state.turns) + 1

    # Use CompileResult directly for metrics
    metrics = CompileResult(
        run_id=f"live-{uuid.uuid4().hex[:12]}",  # Generate a run_id
        text=message,
        tokens=tokens,
        phase_label=rc_dominant_particle,
        delta_psi=round(delta_psi, 3),
        delta_xi=round(delta_xi, 3),
        contradiction_cost=round(contradiction_cost, 3),
        entropy_cost=round(0.0, 3),  # Deprecated
        collapse_risk=round(0.0, 3),  # Deprecated
        resonance_reward=round(0.0, 3),  # Deprecated
        stability_reward=round(0.0, 3),  # Deprecated
        lagrangian=round(rc_lagrangian, 3),
        particles={p.name: round(p.score, 3) for p in compile_result.particles},
        dominant_particle=rc_dominant_particle,
        trajectory=rc_trajectory,
        next_move=rc_next_move,
    )

    if previous:
        tension = rc_confidence
        state.total_tension += tension

    state.turns.append(
        {
            "turn": metrics.turn,
            "text": metrics.text,
            "tokens": metrics.tokens,
            "recursion_depth": round(rc_lagrangian, 3),  # Using lagrangian as proxy for depth
            "phase_label": metrics.phase_label,
            "delta_psi": metrics.delta_psi,
            "delta_xi": metrics.delta_xi,
            "contradiction_cost": metrics.contradiction_cost,
            "entropy_cost": metrics.entropy_cost,
            "collapse_risk": metrics.collapse_risk,
            "resonance_reward": metrics.resonance_reward,
            "stability_reward": metrics.stability_reward,
            "lagrangian": metrics.lagrangian_l_d,
            "particles": {k: v for k, v in metrics.particles.items()},  # Ensure serializable
            "dominant_particle": metrics.dominant_particle,
            "trajectory": metrics.trajectory,
            "next_move": metrics.next_move,
            "total_tension": round(state.total_tension, 3),
        }
    )

    # Keep state bounded.
    state.turns = state.turns[-max_history:]
    return metrics


def compact_particle_line(particles: list[Any]) -> str:
    if not particles:
        return "Neutral field"
    # Assuming particles are CompileResult.Particle objects
    return ", ".join(
        f"{p.name}={p.score:.2f}" for p in sorted(particles, key=lambda p: p.score, reverse=True)
    )


def build_prompt_block(metrics: CompileResult, total_tension: float) -> str:
    return f"""QRFT/MRCOS HOOK OUTPUT
Turn: {metrics.turn}
Phase: {metrics.phase_label}
Symbolic Lagrangian L_t: {metrics.lagrangian:.3f}
ΔΨ meaning drift: {metrics.delta_psi:.3f}
ΔΞ recursion-depth change: {metrics.delta_xi:.3f}
Dominant particle: {metrics.dominant_particle}
Particle signatures: {compact_particle_line(metrics.particles)} # type: ignore
Trajectory: {metrics.trajectory}
Total field tension: {total_tension:.3f}
Next move: {metrics.next_move}
""".strip()


def build_json(metrics: CompileResult, total_tension: float) -> str:
    payload = {
        "turn": metrics.turn,
        "phase": metrics.phase_label,
        "symbolic_lagrangian": metrics.lagrangian,
        "delta_psi": metrics.delta_psi,
        "delta_xi": metrics.delta_xi,
        "contradiction_cost": metrics.contradiction_cost,
        "entropy_cost": metrics.entropy_cost,
        "collapse_risk": metrics.collapse_risk,
        "resonance_reward": metrics.resonance_reward,
        "stability_reward": metrics.stability_reward,
        "dominant_particle": metrics.dominant_particle,
        "particles": metrics.particles,
        "trajectory": metrics.trajectory,
        "next_move": metrics.next_move,
        "total_field_tension": round(total_tension, 3),
    }
    return dumps_json(payload, indent=2)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="QRFT/MRCOS live chat hook")
    parser.add_argument("--message", "-m", help="User message to analyze")
    parser.add_argument(
        "--state-file", default=str(DEFAULT_STATE_FILE), help="Path to persistent QRFT state"
    )
    parser.add_argument(
        "--max-history",
        type=int,
        default=DEFAULT_MAX_HISTORY,
        help="Number of turns to keep in state",
    )
    parser.add_argument("--json", action="store_true", help="Return machine-readable JSON")
    parser.add_argument("--reset", action="store_true", help="Clear QRFT conversation state")
    return parser.parse_args()


async def main() -> int:  # type: ignore
    args = parse_args()
    state_path = Path(args.state_file)

    if args.reset:
        if state_path.exists():
            state_path.unlink()
        return 0

    message = args.message
    if message is None:
        message = sys.stdin.read().strip()
    if not message:
        return 2

    state = LiveState.load(state_path)
    compile_result = await analyze_turn(state, message, max(1, args.max_history))
    state.save(state_path)

    if args.json:
        print(build_json(compile_result, state.total_tension))
    else:
        print(build_prompt_block(compile_result, state.total_tension))
    return 0


if __name__ == "__main__":
    sys.exit(asyncio.run(main()))
