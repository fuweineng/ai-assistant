"""Permission system - deny/ask/allow model."""

import fnmatch
from dataclasses import dataclass
from typing import Literal

PermissionLevel = Literal["deny", "ask", "allow"]


class PermissionResult:
    ALLOWED = "allowed"
    DENIED = "denied"
    ASK = "ask"


@dataclass
class PermissionRule:
    tool: str
    path_pattern: str | None
    level: PermissionLevel
    reason: str | None = None


class PermissionSystem:
    """Three-tier permission system: deny > ask > allow."""

    def __init__(self):
        self.rules = []
        self._load_defaults()

    def _load_defaults(self):
        dangerous = ["rm -rf", "del /f", "format", "rmdir /s", "drop table", "--shutdown"]
        for tool in dangerous:
            self.rules.append(PermissionRule(tool=tool, path_pattern=None, level="deny", reason="High-risk"))

        sensitive = [r"C:\Windows", "/System", "/etc/passwd", r"C:\Program Files\*", "~/.ssh", "~/.aws"]
        for path in sensitive:
            self.rules.append(PermissionRule(tool="*", path_pattern=path, level="ask", reason="Sensitive path"))

    def check(self, tool: str, path: str | None = None, args: dict | None = None) -> PermissionResult:
        for rule in self.rules:
            if rule.tool != "*" and rule.tool != tool:
                continue
            if rule.path_pattern and path and not fnmatch.fnmatch(path, rule.path_pattern):
                continue
            if rule.level == "deny":
                return PermissionResult.DENIED
            if rule.level == "ask":
                return PermissionResult.ASK
            return PermissionResult.ALLOWED
        return PermissionResult.ALLOWED

    def add_rule(self, rule: PermissionRule):
        self.rules.insert(0, rule)

    def remove_rule(self, tool: str, path_pattern: str | None = None):
        self.rules = [r for r in self.rules if not (r.tool == tool and r.path_pattern == path_pattern)]
