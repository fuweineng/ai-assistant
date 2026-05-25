"""Hook system - PreToolUse/PostToolUse/Notification/Stop."""

from dataclasses import dataclass, field
from typing import Callable, Awaitable
from enum import Enum


class HookType(Enum):
    """Types of hooks."""
    PRE_TOOL_USE = "pre_tool_use"
    POST_TOOL_USE = "post_tool_use"
    NOTIFICATION = "notification"
    STOP = "stop"


@dataclass
class HookContext:
    """Context passed to hooks."""
    session_id: str
    user_id: str
    tool: str
    args: dict
    result: dict | None = None  # Available in post/notification hooks
    error: str | None = None


HookFunc = Callable[[HookContext], Awaitable[bool | None]]


@dataclass
class Hook:
    """A hook definition."""
    name: str
    type: HookType
    func: HookFunc
    description: str | None = None


@dataclass
class HookResult:
    """Result from hook execution."""
    allowed: bool
    modified_args: dict | None = None
    message: str | None = None


class HookManager:
    """
    Manages hook scripts for extensible security/custom logic.
    
    Hook types:
    - PRE_TOOL_USE: Called before tool execution, can modify args or block
    - POST_TOOL_USE: Called after tool execution, can modify results
    - NOTIFICATION: Called for important events, fire-and-forget
    - STOP: Called when session ends, for cleanup
    """

    def __init__(self):
        self.hooks: list[Hook] = []

    def register(self, hook: Hook):
        """Register a hook."""
        self.hooks.append(hook)

    def unregister(self, name: str):
        """Unregister a hook by name."""
        self.hooks = [h for h in self.hooks if h.name != name]

    async def run_pre_hooks(self, ctx: HookContext) -> HookResult:
        """Run all pre-tool-use hooks."""
        allowed = True
        modified_args = None

        for hook in self.hooks:
            if hook.type != HookType.PRE_TOOL_USE:
                continue

            try:
                result = await hook.func(ctx)
                if result is False:
                    allowed = False
                elif isinstance(result, dict):
                    modified_args = result
            except Exception as e:
                # Hook error: log and continue
                print(f"Hook {hook.name} error: {e}")

        return HookResult(allowed=allowed, modified_args=modified_args)

    async def run_post_hooks(self, ctx: HookContext):
        """Run all post-tool-use hooks."""
        for hook in self.hooks:
            if hook.type != HookType.POST_TOOL_USE:
                continue

            try:
                await hook.func(ctx)
            except Exception as e:
                print(f"Hook {hook.name} error: {e}")

    async def run_notification_hooks(self, ctx: HookContext):
        """Run all notification hooks (fire-and-forget)."""
        for hook in self.hooks:
            if hook.type != HookType.NOTIFICATION:
                continue

            try:
                await hook.func(ctx)
            except Exception as e:
                print(f"Notification hook {hook.name} error: {e}")

    async def run_stop_hooks(self, session_id: str):
        """Run all stop hooks when session ends."""
        ctx = HookContext(
            session_id=session_id,
            user_id="",
            tool="",
            args={}
        )

        for hook in self.hooks:
            if hook.type != HookType.STOP:
                continue

            try:
                await hook.func(ctx)
            except Exception as e:
                print(f"Stop hook {hook.name} error: {e}")

    def create_hook(
        self,
        name: str,
        hook_type: HookType,
        func: HookFunc,
        description: str | None = None
    ) -> Hook:
        """Create a hook from a function."""
        return Hook(name=name, type=hook_type, func=func, description=description)
