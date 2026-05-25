"""MCP Server - Model Context Protocol implementation."""

from typing import Any
from .base_tool import BaseTool, ToolDefinition, ToolResult


class MCPServer:
    """MCP Server implementing the Model Context Protocol."""

    def __init__(self):
        self.tools: dict[str, BaseTool] = {}

    def register_tool(self, tool: BaseTool):
        self.tools[tool.definition.name] = tool

    def get_tools(self) -> list[ToolDefinition]:
        return [tool.definition for tool in self.tools.values()]

    async def execute_tool(self, name: str, arguments: dict) -> ToolResult:
        if name not in self.tools:
            return ToolResult(False, error=f"Unknown tool: {name}")
        tool = self.tools[name]
        if not tool.validate_args(arguments):
            return ToolResult(False, error=f"Invalid arguments for {name}")
        return await tool.execute(**arguments)

    def get_schema(self) -> dict[str, Any]:
        return {
            "name": "ai-assistant",
            "version": "0.1.0",
            "tools": [{"name": t.definition.name, "description": t.definition.description} for t in self.tools.values()]
        }
