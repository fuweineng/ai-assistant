"""Context Manager - Token budget and compression."""

from dataclasses import dataclass, field
from typing import Literal


MessageRole = Literal["user", "assistant", "system"]


@dataclass
class Message:
    """A message in the conversation context."""
    role: MessageRole
    content: str
    tokens: int = 0


@dataclass
class ContextState:
    """Current state of the context."""
    messages: list[Message] = field(default_factory=list)
    total_tokens: int = 0


class ContextManager:
    """
    Manages context window with token budget.
    When approaching limit, compresses older messages.
    """

    MAX_TOKENS = 200_000
    COMPRESSION_THRESHOLD = 160_000  # 80% of max

    def __init__(self):
        self.state = ContextState()

    def add_message(self, role: MessageRole, content: str, tokens: int | None = None):
        """Add a message to context."""
        tokens = tokens or self._estimate_tokens(content)
        self.state.messages.append(Message(role=role, content=content, tokens=tokens))
        self.state.total_tokens += tokens

    def near_limit(self) -> bool:
        """Check if approaching token limit."""
        return self.state.total_tokens >= self.COMPRESSION_THRESHOLD

    def compress(self):
        """Compress context by summarizing older messages."""
        if len(self.state.messages) > 4:
            # Keep recent 4 messages, summarize the rest
            recent = self.state.messages[-4:]
            summary_token_count = sum(m.tokens for m in self.state.messages[:-4])
            
            summary_msg = Message(
                role="system",
                content=f"[Previous {len(self.state.messages) - 4} messages summarized - ~{summary_token_count} tokens]",
                tokens=summary_token_count
            )
            
            self.state.messages = [summary_msg] + recent
            self.state.total_tokens = sum(m.tokens for m in self.state.messages)

    def get_messages(self) -> list[dict]:
        """Get all messages as dicts for API calls."""
        return [{"role": m.role, "content": m.content} for m in self.state.messages]

    def _estimate_tokens(self, text: str) -> int:
        """Rough token estimation (chars / 4)."""
        return max(1, len(text) // 4)

    def clear(self):
        """Clear all context."""
        self.state = ContextState()
