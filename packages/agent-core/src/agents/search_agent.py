"""Search Agent - Expert at web search and research."""

from base_agent.base_agent import BaseAgent, AgentResult


class SearchAgent(BaseAgent):
    """Expert agent for web search and deep research."""

    name = "search-agent"
    description = "Expert at web search, content extraction, and analysis"

    def __init__(self):
        self.tools = []

    async def execute(self, task: str) -> AgentResult:
        """Execute search operation based on task."""
        task_lower = task.lower()

        try:
            if "搜索" in task or "search" in task_lower:
                query = self._extract_query(task)
                return AgentResult(
                    True,
                    data={"query": query, "action": "search", "message": f"Would search for: {query}"},
                    agent_name=self.name
                )

            elif "联网" in task or "web" in task_lower:
                return AgentResult(True, data={"action": "web_research", "task": task}, agent_name=self.name)

            return AgentResult(True, data={"message": f"Search agent ready for: {task}"}, agent_name=self.name)

        except Exception as e:
            return AgentResult(False, error=str(e), agent_name=self.name)

    def _extract_query(self, task: str) -> str:
        task = task.replace("搜索", "").replace("搜索网页", "").replace("search", "").strip()
        return task if task else "empty query"
