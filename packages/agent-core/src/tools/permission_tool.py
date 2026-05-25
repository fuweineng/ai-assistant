"""Permission checking tool."""

from .base_tool import BaseTool, ToolDefinition, ToolResult
from security.permission import PermissionSystem, PermissionResult


class PermissionTool(BaseTool):
    """Check if a tool execution is permitted."""

    def __init__(self, permission_system=None):
        super().__init__()
        self.permission_system = permission_system or PermissionSystem()

    def get_definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="check_permission",
            description="Check if a tool execution is allowed",
            input_schema={
                "type": "object",
                "properties": {"tool": {"type": "string"}, "path": {"type": "string"}},
                "required": ["tool"]
            }
        )

    async def execute(self, tool: str, path: str | None = None, **kwargs) -> ToolResult:
        result = self.permission_system.check(tool, path)
        return ToolResult(True, result={
            "allowed": result == PermissionResult.ALLOWED,
            "requires_confirmation": result == PermissionResult.ASK,
            "denied": result == PermissionResult.DENIED
        })
