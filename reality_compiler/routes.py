from fastapi import APIRouter, UploadFile, HTTPException
from reality_compiler.compiler import RealityCompiler
from reality_compiler.config import RealityCompilerConfig
from typing import Any, Dict

router = APIRouter()

@router.post("/compile")
async def compile_intent(input_signal: str, pipeline: str = "default") -> Dict[str, Any]:
    """Primary orchestration route replacing Supabase Edge Functions."""
    try:
        config = RealityCompilerConfig.load_from_env()
        compiler = RealityCompiler(config)
        await compiler.initialize()
        result = await compiler.compile_reality(input_signal)
        return result.model_dump()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    return {"status": "MUGETSU", "manifold": "LOCAL_FIRST"}