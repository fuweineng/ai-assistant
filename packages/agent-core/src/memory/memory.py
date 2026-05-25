"""Persistent memory with SQLite + vector search."""

import sqlite3
import time
from pathlib import Path
from dataclasses import dataclass
from typing import Literal, Optional


MessageRole = Literal["user", "assistant", "system"]


@dataclass
class MemoryEntry:
    """A memory entry."""
    id: int
    role: MessageRole
    content: str
    tokens: int
    timestamp: float


@dataclass
class UserPreference:
    """User preference model."""
    user_id: str
    preferred_language: str = "中文"
    theme: str = "dark"
    notification_enabled: bool = True
    privacy_mode: bool = False


class PersistentMemory:
    """Persistent memory with SQLite storage and full-text search."""

    def __init__(self, db_path: str | None = None):
        if db_path is None:
            db_path = str(Path.home() / ".ai-assistant" / "memory.db")
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _init_db(self):
        """Initialize database schema."""
        conn = sqlite3.connect(self.db_path)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                tokens INTEGER NOT NULL,
                timestamp REAL NOT NULL
            )
        """)
        conn.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS memories_fts 
            USING fts5(content, content='memories', content_rowid='id')
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS preferences (
                user_id TEXT PRIMARY KEY,
                preferred_language TEXT,
                theme TEXT,
                notification_enabled INTEGER,
                privacy_mode INTEGER
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS skills (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE,
                content TEXT NOT NULL,
                usage_count INTEGER DEFAULT 0,
                last_used REAL
            )
        """)
        conn.commit()
        conn.close()

    def add(self, role: MessageRole, content: str, tokens: int | None = None):
        """Add a memory entry."""
        tokens = tokens or len(content) // 4
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "INSERT INTO memories (role, content, tokens, timestamp) VALUES (?, ?, ?, ?)",
            (role, content, tokens, time.time())
        )
        # Update FTS index
        cursor = conn.execute("SELECT last_insert_rowid()")
        rowid = cursor.fetchone()[0]
        conn.execute("INSERT INTO memories_fts(rowid, content) VALUES (?, ?)", (rowid, content))
        conn.commit()
        conn.close()

    def search(self, query: str, limit: int = 5) -> list[MemoryEntry]:
        """Full-text search memories."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute(
            """SELECT m.id, m.role, m.content, m.tokens, m.timestamp
               FROM memories m
               JOIN memories_fts fts ON m.id = fts.rowid
               WHERE memories_fts MATCH ?
               ORDER BY m.timestamp DESC LIMIT ?""",
            (query, limit)
        )
        results = [MemoryEntry(*row) for row in cursor.fetchall()]
        conn.close()
        return results

    def get_recent(self, limit: int = 10) -> list[MemoryEntry]:
        """Get recent memories."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute(
            "SELECT id, role, content, tokens, timestamp FROM memories ORDER BY timestamp DESC LIMIT ?",
            (limit,)
        )
        results = [MemoryEntry(*row) for row in cursor.fetchall()]
        conn.close()
        return results

    def save_preference(self, pref: UserPreference):
        """Save user preference."""
        conn = sqlite3.connect(self.db_path)
        conn.execute("""INSERT OR REPLACE INTO preferences 
            (user_id, preferred_language, theme, notification_enabled, privacy_mode) 
            VALUES (?, ?, ?, ?, ?)""",
            (pref.user_id, pref.preferred_language, pref.theme, 
             int(pref.notification_enabled), int(pref.privacy_mode)))
        conn.commit()
        conn.close()

    def get_preference(self, user_id: str) -> Optional[UserPreference]:
        """Get user preference."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute(
            "SELECT * FROM preferences WHERE user_id = ?", (user_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            return UserPreference(*row)
        return None

    def save_skill(self, name: str, content: str):
        """Save or update a skill."""
        conn = sqlite3.connect(self.db_path)
        conn.execute("""INSERT INTO skills (name, content, usage_count, last_used)
            VALUES (?, ?, 1, ?) 
            ON CONFLICT(name) DO UPDATE SET 
            content=excluded.content,
            usage_count=usage_count+1,
            last_used=excluded.last_used""",
            (name, content, time.time()))
        conn.commit()
        conn.close()

    def get_skill(self, name: str) -> Optional[str]:
        """Get skill content by name."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute("SELECT content FROM skills WHERE name = ?", (name,))
        row = cursor.fetchone()
        conn.close()
        return row[0] if row else None

    def get_popular_skills(self, limit: int = 5) -> list[tuple[str, int]]:
        """Get most used skills."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.execute(
            "SELECT name, usage_count FROM skills ORDER BY usage_count DESC LIMIT ?",
            (limit,))
        results = cursor.fetchall()
        conn.close()
        return results
