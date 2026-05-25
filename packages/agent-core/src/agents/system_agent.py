"""System Agent - Expert at system operations."""

from base_agent.base_agent import BaseAgent, AgentResult
from tools.system_tools import (
    RunCommandTool, GetSystemInfoTool, ListProcessesTool, KillProcessTool
)


class SystemAgent(BaseAgent):
    """Expert agent for system operations."""

    name = "system-agent"
    description = "Expert at system info, process management, and settings"

    def __init__(self):
        self.tools = [
            RunCommandTool(),
            GetSystemInfoTool(),
            ListProcessesTool(),
            KillProcessTool(),
        ]

    async def execute(self, task: str) -> AgentResult:
        """Execute system operation based on task."""
        task_lower = task.lower()

        try:
            if "系统信息" in task or "system info" in task_lower:
                result = await self.tools[1].execute()
                return AgentResult(success=True, data=result.result, agent_name=self.name)

            elif "进程" in task or "process" in task_lower:
                result = await self.tools[2].execute()
                return AgentResult(success=True, data=result.result, agent_name=self.name)

            elif "内存" in task or "memory" in task_lower:
                result = await self.tools[1].execute()
                return AgentResult(True, data={
                    "total": result.result.get("memory_total"),
                    "available": result.result.get("memory_available"),
                    "percent": result.result.get("memory_percent")
                }, agent_name=self.name)

            elif "CPU" in task or "cpu" in task_lower:
                result = await self.tools[1].execute()
                return AgentResult(True, data={
                    "count": result.result.get("cpu_count"),
                    "percent": result.result.get("cpu_percent")
                }, agent_name=self.name)

            else:
                return AgentResult(True, data={"message": f"System agent ready for: {task}"}, agent_name=self.name)

        except Exception as e:
            return AgentResult(False, error=str(e), agent_name=self.name)
