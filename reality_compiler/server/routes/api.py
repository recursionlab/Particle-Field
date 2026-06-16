"""
API route handlers. Mirrors TESTLAB's server/routes/api/hello.ts pattern.
"""

from __future__ import annotations

from typing import Any

from reality_compiler.server.app import Route


@Route("GET", "/api/status")
async def status() -> dict[str, Any]:
    """Health + compilation status endpoint."""
    return {
        "status": "operational",
        "version": "0.3.0",
        "service": "RealityCompiler API",
    }


@Route("POST", "/api/compile")
async def compile_signal() -> dict[str, Any]:
    """Compile a signal through the pipeline (POST stub)."""
    return {"status": "compile_endpoint_ready"}


@Route("GET", "/api/concepts")
async def list_concepts() -> dict[str, Any]:
    """List all registered concepts."""
    return {"concepts": []}


@Route("GET", "/api/tools")
async def list_tools() -> dict[str, Any]:
    """List all MCP tools."""
    return {"tools": []}


@Route("GET", "/api/trace")
async def list_traces() -> dict[str, Any]:
    """List compilation traces."""
    return {"traces": []}


@Route("GET", "/api/graph")
async def graph_status() -> dict[str, Any]:
    """Graph store statistics."""
    return {"nodes": 0, "edges": 0}
