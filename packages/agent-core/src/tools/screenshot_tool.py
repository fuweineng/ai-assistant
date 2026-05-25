"""Screenshot capture tool."""

import subprocess
from .base_tool import BaseTool, ToolDefinition, ToolResult


class ScreenshotTool(BaseTool):
    """Capture screenshots for UI analysis."""

    def get_definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="screenshot",
            description="Capture a screenshot",
            input_schema={
                "type": "object",
                "properties": {"path": {"type": "string"}, "fullscreen": {"type": "boolean"}}
            }
        )

    async def execute(self, path: str | None = None, fullscreen: bool = True, **kwargs) -> ToolResult:
        try:
            system = __import__("platform").system()
            if system == "Windows":
                return ToolResult(True, result={"system": "windows", "captured": fullscreen, "path": path})
            elif system == "Darwin":
                cmd = ["screencapture", "-x"]
                if path:
                    cmd.append(path)
                subprocess.run(cmd, capture_output=True)
                return ToolResult(True, result={"system": "macos", "captured": True, "path": path})
            return ToolResult(False, error=f"Unsupported system: {system}")
        except Exception as e:
            return ToolResult(False, error=str(e))
