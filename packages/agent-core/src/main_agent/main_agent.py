"""Main Agent orchestrator - Full ReAct loop."""

from dataclasses import dataclass, field
from typing import Any

from .intent_classifier import IntentClassifier, IntentType
from base_agent.base_agent import AgentResult
from context.context_manager import ContextManager
from agents import FileAgent, SystemAgent, AppAgent, BrowserAgent, SearchAgent


@dataclass
class SecurityCheck:
    """Security check result."""
    allowed: bool
    reason: str | None = None


@dataclass
class ReactStep:
    """A single step in the ReAct loop."""
    thought: str = ""
    action: str | None = None
    observation: str | None = None


class SecurityLayer:
    """Security layer for tool execution."""

    HIGH_RISK_PATTERNS = [
        "rm -rf", "del /f", "format", "rmdir /s",
        "drop table", "delete from", "--shutdown"
    ]

    def check(self, task: str) -> SecurityCheck:
        for pattern in self.HIGH_RISK_PATTERNS:
            if pattern.lower() in task.lower():
                return SecurityCheck(False, f"High-risk pattern detected: {pattern}")
        return SecurityCheck(True)


class MainAgent:
    """Main Agent orchestrator - Full ReAct pattern."""

    def __init__(self):
        self.classifier = IntentClassifier()
        self.context = ContextManager()
        self.security = SecurityLayer()
        self.agents = {
            "file": FileAgent(),
            "system": SystemAgent(),
            "app": AppAgent(),
            "browser": BrowserAgent(),
            "search": SearchAgent(),
        }
        self.react_history: list[ReactStep] = []

    async def run(self, user_input: str) -> dict[str, Any]:
        self.react_history = []
        
        security_result = self.security.check(user_input)
        if not security_result.allowed:
            self.react_history.append(ReactStep(thought=f"Security check failed: {security_result.reason}"))
            return {"success": False, "error": security_result.reason, "intent": "blocked"}

        intent = self.classifier.classify(user_input)
        thought = self._generate_thought(user_input, intent)
        self.react_history.append(ReactStep(thought=thought))

        self.context.add_message("user", user_input)
        result = await self._execute(intent, user_input)
        
        obs = f"Success: {result.data}" if result.success else f"Error: {result.error}"
        self.react_history.append(ReactStep(action=f"Executed {intent}-agent", observation=obs))

        response_text = str(result.data) if isinstance(result, AgentResult) else str(result)
        self.context.add_message("assistant", response_text)

        if self.context.near_limit():
            self.context.compress()
            self.react_history.append(ReactStep(action="Context compression"))

        if isinstance(result, AgentResult):
            return {
                "success": result.success,
                "data": result.data,
                "error": result.error,
                "intent": intent,
                "agent": result.agent_name,
                "reasoning": [s.thought or s.action for s in self.react_history if s.thought or s.action]
            }
        return {"success": True, "data": result, "intent": intent, "agent": intent}

    def _generate_thought(self, task: str, intent: IntentType) -> str:
        thoughts = {
            "file": f"File operation: routing to FileAgent",
            "system": f"System access: routing to SystemAgent",
            "app": f"App control: routing to AppAgent",
            "browser": f"Browser: routing to BrowserAgent",
            "search": f"Search: routing to SearchAgent",
            "general": f"General task analysis"
        }
        return thoughts.get(intent, thoughts["general"])

    async def _execute(self, intent: IntentType, task: str) -> AgentResult:
        if intent in self.agents:
            return await self.agents[intent].execute(task)
        return AgentResult(success=True, data={"message": f"No agent for: {intent}"}, agent_name="main")
    
    def get_reasoning_history(self) -> list[dict]:
        return [{"thought": s.thought, "action": s.action, "observation": s.observation} for s in self.react_history]
