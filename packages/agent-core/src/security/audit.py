"""Audit logging - all tool calls logged."""

import json
import time
from pathlib import Path
from dataclasses import dataclass, asdict
from typing import Any


@dataclass
class AuditEntry:
    """An audit log entry."""
    timestamp: float
    session_id: str
    user_id: str
    tool: str
    args: dict
    result: str  # "success", "denied", "error"
    error: str | None
    duration_ms: float


class AuditLogger:
    """Logs all tool executions for security audit."""

    def __init__(self, log_dir: str | None = None):
        if log_dir is None:
            log_dir = str(Path.home() / ".ai-assistant" / "logs")
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self._current_file: Path | None = None

    def _get_log_file(self) -> Path:
        """Get current log file (daily rotation)."""
        from datetime import datetime
        date = datetime.now().strftime("%Y-%m-%d")
        f = self.log_dir / f"audit_{date}.jsonl"
        if f != self._current_file:
            self._current_file = f
        return f

    def log(self, entry: AuditEntry):
        """Log an audit entry."""
        log_file = self._get_log_file()
        with open(log_file, "a", encoding="utf-8") as f:
            f.write(json.dumps(asdict(entry), ensure_ascii=False) + "\n")

    def log_tool_call(
        self,
        session_id: str,
        user_id: str,
        tool: str,
        args: dict,
        result: str,
        error: str | None = None,
        duration_ms: float = 0
    ):
        """Log a tool call."""
        entry = AuditEntry(
            timestamp=time.time(),
            session_id=session_id,
            user_id=user_id,
            tool=tool,
            args=args,
            result=result,
            error=error,
            duration_ms=duration_ms
        )
        self.log(entry)

    def query(
        self,
        session_id: str | None = None,
        tool: str | None = None,
        limit: int = 100
    ) -> list[AuditEntry]:
        """Query audit logs."""
        from datetime import datetime, timedelta

        results = []
        today = datetime.now()

        # Search last 7 days
        for i in range(7):
            date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
            f = self.log_dir / f"audit_{date}.jsonl"
            if not f.exists():
                continue

            with open(f, encoding="utf-8") as file:
                for line in file:
                    try:
                        entry = AuditEntry(**json.loads(line))
                        if session_id and entry.session_id != session_id:
                            continue
                        if tool and entry.tool != tool:
                            continue
                        results.append(entry)
                        if len(results) >= limit:
                            return results
                    except (json.JSONDecodeError, TypeError):
                        continue

        return results
