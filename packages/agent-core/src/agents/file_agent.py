"""File Agent - Expert at file operations."""

from pathlib import Path
from base_agent.base_agent import BaseAgent, AgentResult, Tool
from tools.file_tools import (
    ReadFileTool, WriteFileTool, ListDirectoryTool, SearchFilesTool, FileStatsTool
)


class FileAgent(BaseAgent):
    """Expert agent for file operations."""

    name = "file-agent"
    description = "Expert at file search, reading, writing, and organization"

    def __init__(self):
        self.tools = [
            ReadFileTool(),
            WriteFileTool(),
            ListDirectoryTool(),
            SearchFilesTool(),
            FileStatsTool(),
        ]

    async def execute(self, task: str) -> AgentResult:
        """Execute file operation based on task."""
        task_lower = task.lower()

        try:
            if "列出" in task or "list" in task_lower:
                path = self._extract_path(task)
                result = await self.tools[2].execute(path=path or ".")
                return AgentResult(success=True, data=result.result, agent_name=self.name)

            elif "读取" in task or "read" in task_lower:
                path = self._extract_path(task)
                if not path:
                    return AgentResult(False, error="No file path specified", agent_name=self.name)
                result = await self.tools[0].execute(path=path)
                return AgentResult(success=True, data=result.result, agent_name=self.name)

            elif "搜索" in task or "find" in task_lower:
                path, pattern = self._extract_search(task)
                result = await self.tools[3].execute(path=path or ".", pattern=pattern or "*")
                return AgentResult(success=True, data=result.result, agent_name=self.name)

            else:
                return AgentResult(True, data={"message": f"File agent ready for: {task}"}, agent_name=self.name)

        except Exception as e:
            return AgentResult(False, error=str(e), agent_name=self.name)

    def _extract_path(self, task: str) -> str | None:
        parts = task.replace("列出", "").replace("读取", "").replace("搜索", "").strip().split()
        return parts[0] if parts else None

    def _extract_search(self, task: str) -> tuple[str | None, str | None]:
        if "*" in task:
            idx = task.index("*")
            pattern = task[idx:task.index(" ", idx) if " " in task[idx:] else len(task)]
            return task[:max(0, idx-20)].strip().split()[-1] if task[:max(0,idx-20)].strip() else ".", pattern
        return ".", "*"
