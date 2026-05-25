"""System operation tools."""

import platform
import subprocess
from .base_tool import BaseTool, ToolDefinition, ToolResult


class RunCommandTool(BaseTool):
    """Run a shell command."""

    def get_definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="run_command",
            description="Run a shell command",
            input_schema={
                "type": "object",
                "properties": {
                    "command": {"type": "string"},
                    "timeout": {"type": "integer"}
                },
                "required": ["command"]
            }
        )

    async def execute(self, command: str, timeout: int = 30, **kwargs) -> ToolResult:
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=timeout)
            return ToolResult(True, result={"stdout": result.stdout, "stderr": result.stderr, "returncode": result.returncode})
        except subprocess.TimeoutExpired:
            return ToolResult(False, error=f"Command timed out after {timeout}s")
        except Exception as e:
            return ToolResult(False, error=str(e))


class GetSystemInfoTool(BaseTool):
    """Get system information."""

    def get_definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="get_system_info",
            description="Get system information",
            input_schema={"type": "object", "properties": {}}
        )

    async def execute(self, **kwargs) -> ToolResult:
        try:
            info = {"os": platform.system(), "os_version": platform.version(), "architecture": platform.machine()}
            try:
                import psutil
                info.update({
                    "cpu_count": psutil.cpu_count(),
                    "cpu_percent": psutil.cpu_percent(interval=0.1),
                    "memory_total": psutil.virtual_memory().total,
                    "memory_available": psutil.virtual_memory().available,
                })
            except ImportError:
                pass
            return ToolResult(True, result=info)
        except Exception as e:
            return ToolResult(False, error=str(e))


class ListProcessesTool(BaseTool):
    """List running processes."""

    def get_definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="list_processes",
            description="List running processes",
            input_schema={"type": "object", "properties": {"limit": {"type": "integer"}}}
        )

    async def execute(self, limit: int = 50, **kwargs) -> ToolResult:
        try:
            import psutil
            processes = []
            for i, p in enumerate(psutil.process_iter(['pid', 'name', 'cpu_percent'])):
                if i >= limit:
                    break
                try:
                    processes.append({"pid": p.info['pid'], "name": p.info['name'], "cpu_percent": p.info['cpu_percent']})
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    pass
            return ToolResult(True, result={"processes": processes, "count": len(processes)})
        except ImportError:
            return ToolResult(False, error="psutil not installed")
        except Exception as e:
            return ToolResult(False, error=str(e))


class KillProcessTool(BaseTool):
    """Kill a process by PID."""

    def get_definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="kill_process",
            description="Kill a process by PID",
            input_schema={"type": "object", "properties": {"pid": {"type": "integer"}}, "required": ["pid"]}
        )

    async def execute(self, pid: int, **kwargs) -> ToolResult:
        try:
            import psutil
            p = psutil.Process(pid)
            p.kill()
            return ToolResult(True, result={"pid": pid, "killed": True})
        except ImportError:
            return ToolResult(False, error="psutil not installed")
        except psutil.NoSuchProcess:
            return ToolResult(False, error=f"Process {pid} not found")
        except Exception as e:
            return ToolResult(False, error=str(e))
