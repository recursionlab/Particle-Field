"""VS Code extension bridge for RealityCompiler.

This script is intentionally small and contract-first. It receives JSON from the
TypeScript extension, normalizes it through the stable ``CompileRequest`` schema,
runs the package compiler, and returns a JSON-safe ``CompileResult`` payload.
"""

from __future__ import annotations

import argparse
import asyncio
import sys
from typing import Any

from pydantic import ValidationError

from reality_compiler.compiler import RealityCompiler
from reality_compiler.schemas import CompileRequest, CompileResult
from reality_compiler.serialization import dumps_json, loads_json
from reality_compiler.state import AsyncStateStore


def load_json_from_text(text: str) -> dict[str, Any]:
    """Parse a JSON object string at the bridge boundary."""
    try:
        parsed = loads_json(text)
    except ValueError as exc:
        raise ValueError(f"Invalid JSON payload: {exc}") from exc
    if not isinstance(parsed, dict):
        raise ValueError("Payload must be a JSON object")
    return parsed


async def compile_payload(payload: dict[str, Any], state_path: str | None) -> dict[str, Any]:
    request = CompileRequest.model_validate(
        {
            "input_signal": payload.get("text", ""),
            "is_rerun": bool(payload.get("is_rerun", False)),
            "reseed_payload": payload.get("reseed_payload"),
            "pipeline_name": payload.get("profile", "compiler"),
        }
    )

    compiler = RealityCompiler()
    result = await compiler.compile_reality(
        input_signal=request.input_signal,
        is_rerun=request.is_rerun,
        reseed_payload=request.reseed_payload,
    )
    stable = CompileResult.from_legacy_result(result)

    if state_path:
        await compiler.store.initialize()
        await compiler.store.save_run(
            stable.run_id, request.model_dump(mode="json"), stable.model_dump(mode="json")
        )

    return stable.model_dump(mode="json")


def reset_state(state_path: str | None) -> dict[str, Any]:
    async def _reset() -> None:
        store = AsyncStateStore(state_path or "reality_state.db")
        await store.initialize()
        await store.reset()
        await store.aclose()

    asyncio.run(_reset())
    return {"summary": "RealityCompiler state reset."}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="RealityCompiler VS Code bridge")
    parser.add_argument("action", choices=("compile", "reset"))
    parser.add_argument("payload_json", nargs="?", default="{}")
    parser.add_argument("--state-path", dest="state_path", default=None)
    args = parser.parse_args(argv)

    try:
        payload = load_json_from_text(args.payload_json or "{}")
        if args.action == "compile":
            output = asyncio.run(compile_payload(payload, args.state_path))
        else:
            output = reset_state(args.state_path)
    except (ValidationError, ValueError) as exc:
        output = {
            "status": "error",
            "summary": "Invalid RealityCompiler request.",
            "error": str(exc),
        }
    except Exception as exc:  # pragma: no cover - defensive bridge boundary
        output = {
            "status": "error",
            "summary": "RealityCompiler bridge failure.",
            "error": str(exc),
        }

    output_text = dumps_json(output)
    sys.stdout.write(output_text + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
