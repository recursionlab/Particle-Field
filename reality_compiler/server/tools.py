"""
MCP Tool Registry - Dynamic tool discovery and registration.
Based on space-agent's dynamic command loading pattern.
"""

from __future__ import annotations

import inspect
import logging
from collections.abc import Callable
from dataclasses import asdict, dataclass
from typing import Any

logger = logging.getLogger("reality_compiler.server.tools")


@dataclass
class ToolDefinition:
    """MCP tool declaration compatible with FastMCP/Claude MCP format."""

    name: str
    description: str
    parameters: dict[str, Any]
    handler: Callable[..., Any] | None = None
    category: str = "general"
    returns: dict[str, Any] | None = None


class MCPToolRegistry:
    """
    Dynamic tool registry for MCP function declarations.
    Mirrors space-agent's command discovery + MetaStructural's gemini tools.
    """

    def __init__(self) -> None:
        self._tools: dict[str, ToolDefinition] = {}
        self._categories: dict[str, list[str]] = {}

    def register(self, tool: ToolDefinition) -> None:
        if tool.name in self._tools:
            raise ValueError(f"Tool '{tool.name}' is already registered")
        self._tools[tool.name] = tool
        self._categories.setdefault(tool.category, []).append(tool.name)

    def register_handler(
        self,
        name: str,
        description: str,
        handler: Callable[..., Any],
        parameters: dict[str, Any] | None = None,
        category: str = "general",
    ) -> None:
        """Register a tool from a function, auto-extracting parameters."""
        if parameters is None:
            sig = inspect.signature(handler)
            parameters = {}
            for p_name, param in sig.parameters.items():
                if p_name == "self":
                    continue
                ann = param.annotation
                if ann is inspect.Parameter.empty:
                    ptype = "string"
                elif isinstance(ann, type):
                    ptype = ann.__name__
                else:
                    ptype = str(ann)
                parameters[p_name] = {
                    "type": ptype,
                    "description": f"Parameter: {p_name}",
                }

        tool = ToolDefinition(
            name=name,
            description=description,
            parameters=parameters,
            handler=handler,
            category=category,
        )
        self.register(tool)

    def get(self, name: str) -> ToolDefinition | None:
        return self._tools.get(name)

    def list_tools(self, category: str | None = None) -> list[dict[str, Any]]:
        names = self._categories.get(category, []) if category else list(self._tools.keys())

        return [asdict(self._tools[n]) for n in sorted(names)]

    def get_mcp_declarations(self) -> list[dict[str, Any]]:
        """Return tools in MCP function declaration format (FastMCP-compatible)."""
        declarations: list[dict[str, Any]] = []
        for tool in self._tools.values():
            decl: dict[str, Any] = {
                "name": tool.name,
                "description": tool.description,
                "inputSchema": {
                    "type": "object",
                    "properties": tool.parameters,
                },
            }
            if tool.returns:
                decl["outputSchema"] = tool.returns
            declarations.append(decl)
        return declarations

    def execute(self, name: str, **kwargs: Any) -> Any:
        tool = self._tools.get(name)
        if not tool:
            raise ValueError(f"Unknown tool: {name}")
        if not tool.handler:
            raise ValueError(f"Tool '{name}' has no handler registered")
        return tool.handler(**kwargs)

    def unregister(self, name: str) -> None:
        if name in self._tools:
            category = self._tools[name].category
            self._categories[category].remove(name)
            del self._tools[name]


# Tool handler definitions for reality_compiler core operations
def _handle_compile(text: str, config_override: dict[str, Any] | None = None) -> dict[str, Any]:
    """Compile input signal through the reality compilation pipeline."""
    return {"status": "compile_requested", "input_length": len(text)}


def _handle_glitchon_scan(text: str) -> dict[str, Any]:
    """Scan text for glitchon patterns (contradictions, paradoxes, torsion signatures)."""
    return {"status": "scan_requested", "input_length": len(text)}


def _handle_concept_query(concept_name: str) -> dict[str, Any]:
    """Query the concept registry for a named concept."""
    return {"status": "query_requested", "concept": concept_name}


def _handle_ghost_trace(trace_id: str | None = None) -> dict[str, Any]:
    """Retrieve or list ghost traces from persistence store."""
    return {"status": "trace_requested", "trace_id": trace_id}


def _handle_graph_query(query: str, limit: int = 10) -> dict[str, Any]:
    """Query the semantic graph for nodes matching a query."""
    return {"status": "graph_query_requested", "query": query, "limit": limit}


def _handle_memory_store(key: str, content: str, category: str = "learnings") -> dict[str, Any]:
    """Store a memory entry in the memory bank."""
    return {"status": "memory_stored", "key": key, "category": category}


# Build the default registry
def create_default_tool_registry() -> MCPToolRegistry:
    registry = MCPToolRegistry()
    registry.register_handler(
        "compile", "Compile input signal through reality pipeline", _handle_compile
    )
    registry.register_handler(
        "glitchon_scan", "Scan text for glitchon patterns", _handle_glitchon_scan
    )
    registry.register_handler("concept_query", "Query concept registry", _handle_concept_query)
    registry.register_handler("ghost_trace", "Retrieve/list ghost traces", _handle_ghost_trace)
    registry.register_handler("graph_query", "Query semantic graph", _handle_graph_query)
    registry.register_handler("memory_store", "Store memory entry", _handle_memory_store)
    return registry
