"""Local Model - llama.cpp integration for privacy mode."""

import subprocess
import threading
import json
from pathlib import Path
from typing import Optional


class LocalModelServer:
    """
    Manages local llama.cpp server for privacy mode.
    """

    def __init__(self, model_path: str | None = None, port: int = 8081):
        self.model_path = model_path
        self.port = port
        self.process: Optional[subprocess.Popen] = None
        self._lock = threading.Lock()

    def start(self):
        """Start llama.cpp server."""
        with self._lock:
            if self.process:
                return

            # Default model path if not set
            if not self.model_path:
                model_dir = Path.home() / ".ai-assistant" / "models"
                models = list(model_dir.glob("*.bin")) + list(model_dir.glob("*.gguf"))
                if models:
                    self.model_path = str(models[0])

            if not self.model_path:
                print("No model found. Download a GGUF model to ~/.ai-assistant/models/")
                return

            cmd = [
                "llama-server",
                "-m", self.model_path,
                "-p", str(self.port),
                "--host", "127.0.0.1"
            ]

            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            print(f"Local model server started on port {self.port}")

    def stop(self):
        """Stop llama.cpp server."""
        with self._lock:
            if self.process:
                self.process.terminate()
                self.process.wait(timeout=5)
                self.process = None
                print("Local model server stopped")

    def is_running(self) -> bool:
        """Check if server is running."""
        if not self.process:
            return False
        return self.process.poll() is None

    @property
    def url(self) -> str:
        """Get server URL."""
        return f"http://127.0.0.1:{self.port}"
