"""
server package for RealityCompiler - MCP tools, FastAPI scaffolding, prompt validation.
"""

from .app import Route, RouteRegistry, ServerConfig, create_app, run_server
from .tools import MCPToolRegistry, ToolDefinition, create_default_tool_registry

__all__ = [
    "MCPToolRegistry",
    "ToolDefinition",
    "create_default_tool_registry",
    "RouteRegistry",
    "ServerConfig",
    "create_app",
    "Route",
    "run_server",
]
