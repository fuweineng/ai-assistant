"""Working Memory - Session-scoped context management."""

from dataclasses import field
from typing import Any

from context.context_manager import ContextManager, Message, MessageRole


class WorkingMemory:
    """Working memory for current session."""

    def __init__(self, max_tokens: int = 200_000):
        self.context = ContextManager()
        self.session_id = None
        self.metadata: dict = field(default_factory=dict)

    def set_session(self, session_id: str):
        self.session_id = session_id

    def add_user_message(self, content: str):
        self.context.add_message("user", content)

    def add_assistant_message(self, content: str):
        self.context.add_message("assistant", content)

    def get_conversation(self) -> list[dict]:
        return self.context.get_messages()

    def needs_compression(self) -> bool:
        return self.context.near_limit()

    def compress(self):
        self.context.compress()

    def clear(self):
        self.context.clear()
