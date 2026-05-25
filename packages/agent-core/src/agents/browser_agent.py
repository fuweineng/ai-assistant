"""Browser Agent - Expert at browser operations."""

import re
from base_agent.base_agent import BaseAgent, AgentResult


class BrowserAgent(BaseAgent):
    """Expert agent for browser operations."""

    name = "browser-agent"
    description = "Expert at web navigation, form filling, and content extraction"

    def __init__(self):
        self.tools = []

    async def execute(self, task: str) -> AgentResult:
        """Execute browser operation based on task."""
        task_lower = task.lower()

        try:
            if "打开网页" in task or "访问" in task or "navigate" in task_lower:
                url = self._extract_url(task)
                return AgentResult(True, data={"url": url, "action": "navigate"}, agent_name=self.name)

            elif "点击" in task or "click" in task_lower:
                element = self._extract_element(task)
                return AgentResult(True, data={"element": element, "action": "click"}, agent_name=self.name)

            elif "填写" in task or "fill" in task_lower:
                return AgentResult(True, data={"action": "fill_form", "task": task}, agent_name=self.name)

            return AgentResult(True, data={"message": f"Browser agent ready for: {task}"}, agent_name=self.name)

        except Exception as e:
            return AgentResult(False, error=str(e), agent_name=self.name)

    def _extract_url(self, task: str) -> str | None:
        url_pattern = r'https?://[^\s]+'
        match = re.search(url_pattern, task)
        if match:
            return match.group(0)
        domain_pattern = r'(?:www\.)?[a-zA-Z0-9-]+\.[a-zA-Z]{2,}(?:/[^\s]*)?'
        match = re.search(domain_pattern, task)
        return match.group(0) if match else None

    def _extract_element(self, task: str) -> str | None:
        task = task.replace("点击", "").replace("click", "").strip()
        return task if task else None
