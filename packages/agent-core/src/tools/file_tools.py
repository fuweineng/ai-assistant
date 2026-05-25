"""File operation tools."""

from pathlib import Path
from .base_tool import BaseTool, ToolDefinition, ToolResult


class ReadFileTool(BaseTool):
    """Read contents of a file."""

    def get_definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="read_file",
            description="Read the contents of a file",
            input_schema={
                "type": "object",
                "properties": {"path": {"type": "string", "description": "Absolute path to file"}},
                "required": ["path"]
            }
        )

    async def execute(self, path: str, **kwargs) -> ToolResult:
        try:
            p = Path(path)
            if not p.exists():
                return ToolResult(False, error=f"File not found: {path}")
            if not p.is_file():
                return ToolResult(False, error=f"Not a file: {path}")
            content = p.read_text(encoding="utf-8")
            return ToolResult(True, result={"content": content, "path": str(p)})
        except Exception as e:
            return ToolResult(False, error=str(e))


class WriteFileTool(BaseTool):
    """Write contents to a file."""

    def get_definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="write_file",
            description="Write content to a file",
            input_schema={
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "content": {"type": "string"}
                },
                "required": ["path", "content"]
            }
        )

    async def execute(self, path: str, content: str, **kwargs) -> ToolResult:
        try:
            p = Path(path)
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(content, encoding="utf-8")
            return ToolResult(True, result={"path": str(p), "bytes": len(content)})
        except Exception as e:
            return ToolResult(False, error=str(e))


class ListDirectoryTool(BaseTool):
    """List files in a directory."""

    def get_definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="list_directory",
            description="List files in a directory",
            input_schema={
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "recursive": {"type": "boolean"}
                },
                "required": ["path"]
            }
        )

    async def execute(self, path: str, recursive: bool = False, **kwargs) -> ToolResult:
        try:
            p = Path(path)
            if not p.exists():
                return ToolResult(False, error=f"Directory not found: {path}")
            entries = []
            if recursive:
                for item in p.rglob("*"):
                    entries.append({"name": item.name, "path": str(item), "is_dir": item.is_dir()})
            else:
                for item in p.iterdir():
                    entries.append({"name": item.name, "path": str(item), "is_dir": item.is_dir()})
            return ToolResult(True, result={"entries": entries, "count": len(entries)})
        except Exception as e:
            return ToolResult(False, error=str(e))


class SearchFilesTool(BaseTool):
    """Search for files by pattern."""

    def get_definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="search_files",
            description="Search for files matching a pattern",
            input_schema={
                "type": "object",
                "properties": {
                    "path": {"type": "string"},
                    "pattern": {"type": "string"}
                },
                "required": ["path", "pattern"]
            }
        )

    async def execute(self, path: str, pattern: str, **kwargs) -> ToolResult:
        try:
            p = Path(path)
            if not p.exists():
                return ToolResult(False, error=f"Path not found: {path}")
            matches = list(p.rglob(pattern))
            results = [{"name": m.name, "path": str(m)} for m in matches[:100]]
            return ToolResult(True, result={"matches": results, "count": len(results)})
        except Exception as e:
            return ToolResult(False, error=str(e))


class FileStatsTool(BaseTool):
    """Get file/directory statistics."""

    def get_definition(self) -> ToolDefinition:
        return ToolDefinition(
            name="file_stats",
            description="Get file or directory statistics",
            input_schema={
                "type": "object",
                "properties": {"path": {"type": "string"}},
                "required": ["path"]
            }
        )

    async def execute(self, path: str, **kwargs) -> ToolResult:
        try:
            p = Path(path)
            if not p.exists():
                return ToolResult(False, error=f"Path not found: {path}")
            stat = p.stat()
            return ToolResult(True, result={
                "path": str(p), "is_file": p.is_file(), "is_dir": p.is_dir(),
                "size": stat.st_size, "modified": stat.st_mtime
            })
        except Exception as e:
            return ToolResult(False, error=str(e))
