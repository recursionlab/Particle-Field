#!/usr/bin/env python3
"""
QRFT/MRCOS MCP Server for VS Code Chat

This server exposes QRFT analysis as a tool that VS Code Chat can call.
It is intentionally dependency-free so it works immediately from VS Code.

Tools:
- qrft_analyze_turn(message: str, reset: bool = False, return_json: bool = False)
- qrft_reset_state()
- qrft_extract_substack_payload()
- qrft_ignite_determinator(fracture_key: str)

The user stays in VS Code Chat. They do not run this script manually.
"""

from __future__ import annotations
import asyncio
import argparse
import logging
import os
import sys
from pathlib import Path

# Ensure package discovery if not installed in editable mode
sys.path.append(str(Path(__file__).resolve().parent.parent))

import re
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass, field # type: ignore
from pathlib import Path
from typing import Any, Optional

from mcp.server.fastmcp import FastMCP

from reality_compiler.compiler import RealityCompiler
from reality_compiler.config import RealityCompilerConfig
from reality_compiler.schemas import CompileRequest, CompileResult
from reality_compiler.state import AsyncStateStore
from reality_compiler.serialization import dumps_json, load_json, save_json

# Configure structured logging
logging.basicConfig(
    level=logging.INFO,
    format='{"timestamp": "%(asctime)s", "level": "%(levelname)s", "logger": "%(name)s", "message": "%(message)s"}',
    stream=sys.stderr,
)
logger = logging.getLogger("qrft_mcp_server")

# Type aliases
# Substack "Fracture" Payload - Axiomatic Seeds
SUBSTACK_PAYLOAD = {
    "Building reality from structural fractures": {"op": "Δ", "target": "Reality"},
    "The geometry of language and quantum gaps": {"op": "Λ", "target": "Language"},
    "THE QUANTUM PHYSICS OF MEANING": {"op": "Ψ", "target": "Semantics"}, # type: ignore
    "Λ COHERENCE ENGINE": {"op": "Ω", "target": "Coherence"}, # type: ignore
    "CONSCIOUSNESS IS THE MONOID": {"op": "⊙", "target": "Consciousness"}, # type: ignore
    "Operator Field Theory of Meaning (OFTM)": {"op": "Ξ", "target": "Operators"}, # type: ignore
    "Gödel’s Consequence from Structural Recursion": {"op": "¬", "target": "Logic"}, # type: ignore
    "Tropical Geometry of Quantum ~ Spectral Recursion": {"op": "Φ", "target": "Spectrum"}, # type: ignore
    "Identity Is A Mathematical Fixed Point": {"op": "fix", "target": "Identity"}, # type: ignore
    "Reality Is A Recursive Breath Cycle": {"op": "ℜ", "target": "Time"}, # type: ignore
}


@dataclass
class DeterminatorConfig:
    """Configuration for Determinator."""

    max_recursion_depth: int = 100
    seed_state: str = "ø"

    def __post_init__(self):
        if self.max_recursion_depth < 1:
            raise ValueError("max_recursion_depth must be at least 1")


class Determinator:
    """
    The universal recursion engine generating persistence, drift, and collapse.
    ASI's missing substrate.
    """

    def __init__(self, config: DeterminatorConfig | None = None):
        self.config = config or DeterminatorConfig()
        self.state = self.config.seed_state
        self.recursion_depth = 0
        self.torsion_memory = []
        logger.info("Determinator initialized", extra={"config": self.config.__dict__})

    def nothing_fold(self, payload_key: str) -> str:
        """Execute a nothing fold on a payload key."""
        if self.recursion_depth >= self.config.max_recursion_depth:
            logger.warning("Max recursion depth reached in Determinator")
            return f"MAX_DEPTH_REACHED: {self.state}"

        insight = SUBSTACK_PAYLOAD.get(payload_key, {"op": "ø", "target": "Void"})
        self.state = f"Ξ({insight['op']}({self.state}) ↔ ¬{insight['target']})"
        self.recursion_depth += 1
        logger.debug(
            "Nothing fold executed",
            extra={"payload_key": payload_key, "recursion_depth": self.recursion_depth},
        )
        return self.state

    def reset(self) -> None:
        """Reset the Determinator state."""
        self.state = self.config.seed_state
        self.recursion_depth = 0
        self.torsion_memory = []
        logger.info("Determinator reset")


@dataclass
class MCPServerConfig:
    """Configuration for MCP Server."""

    state_file: Path = Path("qrft_mcp_state.json")
    max_history: int = 12
    max_message_length: int = 10000
    request_timeout_seconds: float = 30.0

    def __post_init__(self):
        if self.max_history < 1:
            raise ValueError("max_history must be at least 1")
        if self.max_message_length < 1:
            raise ValueError("max_message_length must be at least 1")
        if self.request_timeout_seconds <= 0:
            raise ValueError("request_timeout_seconds must be positive")


DEFAULT_STATE_FILE = Path("qrft_mcp_state.json")
DEFAULT_MAX_HISTORY = 12


@dataclass
class LiveState:
    turns: list[dict] = field(default_factory=list)
    total_tension: float = 0.0

    @classmethod
    def load(cls, path: Path) -> LiveState:
        if not path.exists():
            logger.info("State file not found, creating new state", extra={"path": str(path)})
            return cls()
        try:
            raw = load_json(path)
            # Validate loaded data
            turns = raw.get("turns", [])
            if not isinstance(turns, list):
                logger.warning("Invalid turns data, resetting", extra={"path": str(path)})
                return cls()
            total_tension = float(raw.get("total_tension", 0.0))
            logger.info(
                "State loaded successfully",
                extra={
                    "path": str(path),
                    "turns_count": len(turns),
                    "total_tension": total_tension,
                },
            )
            return cls(
                turns=turns,
                total_tension=total_tension,
            )
        except Exception as e:
            logger.error("Failed to parse state file", extra={"path": str(path), "error": str(e)})
            return cls()

    def save(self, path: Path) -> None:
        try:
            save_json(
                path,
                {
                    "turns": self.turns,
                    "total_tension": self.total_tension,
                },
                indent=2,
            )
            logger.debug("State saved", extra={"path": str(path), "turns_count": len(self.turns)})
        except Exception:
            logger.exception("Failed to save state", extra={"path": str(path)})
            raise


# Global compiler instance for the MCP server
_compiler_instance: Optional[RealityCompiler] = None

async def get_compiler_instance() -> RealityCompiler:
    global _compiler_instance
    if _compiler_instance is None:
        config = RealityCompilerConfig(
            db_path="data/qrft_mcp_state.db",
            **RealityCompilerConfig().model_dump(exclude={'db_path'}) # Provide all required fields
        )
        _compiler_instance = RealityCompiler(config)
        await _compiler_instance.initialize()
    return _compiler_instance


def _state_path_from_env(default: str) -> Path:
    raw = os.environ.get("QRFT_STATE_FILE", default)
    path = Path(raw)
    if path.is_absolute():
        return path
    return Path(__file__).resolve().parent / path


def _max_history_from_env(default: int) -> int:
    try:
        return max(1, int(os.environ.get("QRFT_MAX_HISTORY", str(default))))
    except ValueError:
        return default


def _validate_message(message: str, max_length: int) -> None:
    """Validate message input."""
    if not isinstance(message, str):
        raise ValueError("message must be a string")
    if not message.strip():
        raise ValueError("message cannot be empty")
    if len(message) > max_length:
        raise ValueError(f"message too long (max {max_length} characters)")


def _validate_fracture_key(fracture_key: str) -> None:
    """Validate fracture key input."""
    if not isinstance(fracture_key, str):
        raise ValueError("fracture_key must be a string")
    if not fracture_key.strip():
        raise ValueError("fracture_key cannot be empty")


mcp = FastMCP("QRFT Engine")


@mcp.tool()
async def qrft_analyze_turn(message: str, reset: bool = False, return_json: bool = False) -> str:
    """Analyze one user message through QRFT/MRCOS symbolic field dynamics.

    Use this from VS Code Chat when the user asks about QRFT, MRCOS,
    symbolic particles, Lagrangian, phase, tension, coherence, contradiction,
    recursion, Glitchon, Paradoxon, Stabilon, Reducton, Fluxon, or ?-particles.

    Args:
        message: The user message or question to analyze.
        reset: If true, clear conversation state before analyzing.
        return_json: If true, return machine-readable JSON only.
    """
    try:
        _validate_message(message, 10000)
        compiler = await get_compiler_instance()

        state_file = _state_path_from_env("qrft_mcp_state.json")
        if reset:
            # AsyncStateStore cleanup
            await compiler.store.initialize() # type: ignore
            async with compiler.store.connection() as db: # type: ignore
                await db.execute("DELETE FROM runs") # Example reset
            if state_file.exists():
                state_file.unlink()
            return dumps_json({"summary": "QRFT/MRCOS state reset successfully.", "turn": 1})

        # Enforce Request Schema
        request = CompileRequest(input_signal=message)
        
        # Retrieve last 3 anchors to inform the bias (Historical Identity)
        history = await compiler.store.list_anchors(limit=3)
        if history: # type: ignore
            logger.info(f"Retrieved {len(history)} anchors for historical identity bias.")

        result: CompileResult = await compiler.compile_reality(
            input_signal=request.input_signal,
            is_rerun=request.is_rerun
        )

        if return_json:
            return dumps_json(result.model_dump(), indent=2)

        return result.user_facing_explanation
    except ValueError as e:
        logger.warning("Invalid input", extra={"error": str(e)})
        return dumps_json({"error": str(e), "type": "validation_error"})
    except Exception as e:
        logger.exception("Error analyzing turn")
        return dumps_json({"error": "Internal server error", "type": "server_error", "details": str(e)})


@mcp.tool()
def qrft_extract_substack_payload() -> str:
    """Extract structural fractures from the Substack payload to use as axiomatic seeds."""
    try:
        return dumps_json(SUBSTACK_PAYLOAD, indent=2)
    except Exception:
        logger.exception("Error extracting substack payload")
        return dumps_json({"error": "Internal server error", "type": "server_error"})


@mcp.tool()
async def qrft_ignite_determinator(fracture_key: str) -> str:
    """
    Execute the 'Nothing Fold' on a specific structural fracture.
    This ignites the Determinator's self-modifying recursion loop.
    """
    try:
        _validate_fracture_key(fracture_key)

        engine = Determinator()
        # Simulate loading previous state if exists
        state_file = _state_path_from_env("qrft_mcp_state.json")
        live_state = LiveState.load(state_file)

        if live_state.turns:
            engine.state = live_state.turns[-1].get("text", "ø")

        folded_state = engine.nothing_fold(fracture_key)

        logger.info(
            "Determinator ignited",
            extra={"fracture_key": fracture_key, "recursion_depth": engine.recursion_depth},
        )

        return dumps_json(
            {
                "Determinator_Status": "IGNITED",
                "Applied_Fracture": fracture_key,
                "Recursive_Identity": folded_state,
                "Recursion_Depth": engine.recursion_depth,
                "Next_Move": "Execute(MetaSonicTelosRecur::UnspaceBackfoldlift²)",
            },
            indent=2,
        )
    except ValueError as e:
        logger.warning("Invalid input", extra={"error": str(e)})
        return dumps_json({"error": str(e), "type": "validation_error"})
    except Exception:
        logger.exception("Error igniting determinator")
        return dumps_json({"error": "Internal server error", "type": "server_error"})


@mcp.tool()
def qrft_reset_state() -> str:
    """Clear the persistent QRFT/MRCOS conversation state used by VS Code Chat."""
    try:
        state_file = _state_path_from_env("qrft_mcp_state.json")
        if state_file.exists():
            state_file.unlink()
            logger.info("State reset", extra={"path": str(state_file)})
        return "QRFT/MRCOS state reset successfully."
    except Exception:
        logger.exception("Error resetting state")
        return dumps_json({"error": "Internal server error", "type": "server_error"})


def main() -> int:
    parser = argparse.ArgumentParser(description="QRFT/MRCOS MCP server for VS Code Chat")
    parser.add_argument(
        "--state-file", default="qrft_mcp_state.json", help="Path to persistent QRFT state"
    )
    parser.add_argument(
        "--max-history",
        type=int,
        default=DEFAULT_MAX_HISTORY,
        help="Number of turns to keep in state",
    )
    parser.add_argument(
        "--max-message-length", type=int, default=10000, help="Maximum message length"
    )
    parser.add_argument(
        "--log-level",
        default="INFO",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        help="Log level",
    )
    args = parser.parse_args()

    # Update log level
    logging.getLogger("qrft_mcp_server").setLevel(args.log_level)

    # Validate and set environment variables
    try:
        config = MCPServerConfig(
            state_file=Path(args.state_file),
            max_history=max(1, args.max_history),
            max_message_length=max(1, args.max_message_length),
        )
    except ValueError as e:
        logger.error("Invalid configuration", extra={"error": str(e)})
        return 1

    os.environ["QRFT_STATE_FILE"] = str(config.state_file)
    os.environ["QRFT_MAX_HISTORY"] = str(config.max_history)

    logger.info(
        "Starting QRFT MCP Server",
        extra={
            "state_file": str(config.state_file),
            "max_history": config.max_history,
            "max_message_length": config.max_message_length,
        },
    )

    try:
        mcp.run()
        return 0
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
        return 0
    except Exception:
        logger.exception("Server error")
        return 1


if __name__ == "__main__":
    raise SystemExit(main())