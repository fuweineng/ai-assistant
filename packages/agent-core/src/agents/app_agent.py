"""App Agent - Expert at application operations."""

import subprocess
from base_agent.base_agent import BaseAgent, AgentResult


class AppAgent(BaseAgent):
    """Expert agent for application operations."""

    name = "app-agent"
    description = "Expert at launching, closing, and automating applications"

    def __init__(self):
        self.tools = []

    async def execute(self, task: str) -> AgentResult:
        """Execute app operation based on task."""
        task_lower = task.lower()

        try:
            if "启动" in task or "launch" in task_lower or "open" in task_lower:
                app_name = self._extract_app_name(task)
                if app_name:
                    if subprocess.os.name == 'nt':
                        subprocess.Popen(f'start "" "{app_name}"', shell=True)
                    else:
                        subprocess.Popen(['open', '-a', app_name])
                    return AgentResult(True, data={"launched": app_name}, agent_name=self.name)

            elif "关闭" in task or "quit" in task_lower or "kill" in task_lower:
                app_name = self._extract_app_name(task)
                if app_name and subprocess.os.name == 'nt':
                    subprocess.run(f'taskkill /IM "{app_name}.exe" /F', shell=True)
                    return AgentResult(True, data={"closed": app_name}, agent_name=self.name)

            return AgentResult(True, data={"message": f"App agent ready for: {task}"}, agent_name=self.name)

        except Exception as e:
            return AgentResult(False, error=str(e), agent_name=self.name)

    def _extract_app_name(self, task: str) -> str | None:
        task = task.replace("启动", "").replace("关闭", "").replace("打开", "").strip()
        if '"' in task:
            return task.split('"')[1] if '"' in task else None
        return task.split()[0] if task else None
