"""Base Agent abstract class."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Tool:
    """Represents a tool that an Agent can use."""
    name: str
    description: str
    schema: dict = field(default_factory=dict)


@dataclass
class AgentResult:
    """Result returned by an Agent execution."""
    success: bool
    data: Any = None
    error: str | None = None
    agent_name: str = ""


class BaseAgent(ABC):
    """Abstract base class for all expert agents."""

    name: str = "base"
    description: str = "Base agent"
    tools: list[Tool] = field(default_factory=list)

    @abstractmethod
    async def execute(self, task: str) -> AgentResult:
        """Execute a task and return the result."""
        pass

    def can_handle(self, task: str) -> bool:
        """Check if this agent can handle the given task."""
        return True

    def get_tools_description(self) -> str:
        """Get description of available tools."""
        return "\n".join(f"- {t.name}: {t.description}" for t in self.tools)
