from typing import Any

from fastapi import APIRouter, HTTPException  # type: ignore[import-not-found]

from reality_compiler.compiler import RealityCompiler
from reality_compiler.config import RealityCompilerConfig

router = APIRouter()


@router.post("/compile")  # type: ignore[untyped-decorator]
async def compile_intent(input_signal: str, pipeline: str = "default") -> dict[str, Any]:
    """Primary orchestration route replacing Supabase Edge Functions."""
    try:
        config = RealityCompilerConfig.load_from_env()
        compiler = RealityCompiler(config)
        await compiler.initialize()
        result = await compiler.compile_reality(input_signal)
        return result.model_dump()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e)) from e


@router.get("/health")  # type: ignore[untyped-decorator]
async def health_check() -> dict[str, str]:
    return {"status": "MUGETSU", "manifold": "LOCAL_FIRST"}
