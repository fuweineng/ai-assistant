"""Base tool class for MCP protocol."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class ToolDefinition:
    """Tool definition for MCP schema."""
    name: str
    description: str
    input_schema: dict = field(default_factory=dict)


@dataclass
class ToolResult:
    """Result from tool execution."""
    success: bool
    result: Any = None
    error: str | None = None


class BaseTool(ABC):
    """Abstract base class for all tools."""

    def __init__(self):
        self.definition = self.get_definition()

    @abstractmethod
    def get_definition(self) -> ToolDefinition:
        """Return tool definition."""
        pass

    @abstractmethod
    async def execute(self, **kwargs) -> ToolResult:
        """Execute the tool with given arguments."""
        pass

    def validate_args(self, args: dict) -> bool:
        """Validate arguments against schema."""
        required = self.definition.input_schema.get("required", [])
        return all(arg in args for arg in required)
