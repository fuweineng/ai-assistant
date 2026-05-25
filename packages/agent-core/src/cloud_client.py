"""Cloud Client - Claude API integration for efficiency mode."""

import os
import httpx
from dataclasses import dataclass
from typing import Literal, Optional


Mode = Literal["efficiency", "privacy"]


@dataclass
class ModelConfig:
    """Model configuration."""
    name: str
    max_tokens: int
    temperature: float


class CloudClient:
    """
    Cloud client for efficiency mode with Claude API.
    Handles model routing and API calls.
    """

    MODELS = {
        "sonnet": ModelConfig("claude-sonnet-4-20250514", 200000, 0.7),
        "haiku": ModelConfig("claude-haiku-4-5-20251001", 200000, 0.7),
        "opus": ModelConfig("claude-opus-4-7", 200000, 0.9),
    }

    def __init__(self, api_key: str | None = None):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.base_url = "https://api.anthropic.com/v1"
        self.model = "sonnet"

    async def chat(self, messages: list[dict], system: str | None = None) -> str:
        """Send chat request to Claude API."""
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY not set")

        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        }

        payload = {
            "model": self.MODELS[self.model].name,
            "max_tokens": self.MODELS[self.model].max_tokens,
            "messages": messages
        }

        if system:
            payload["system"] = system

        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/messages",
                headers=headers,
                json=payload,
                timeout=60.0
            )
            response.raise_for_status()
            data = response.json()
            return data["content"][0]["text"]

    def set_model(self, model: Literal["sonnet", "haiku", "opus"]):
        """Switch between models."""
        if model in self.MODELS:
            self.model = model


class LocalClient:
    """
    Local client for privacy mode with llama.cpp.
    Falls back to local inference when offline.
    """

    def __init__(self, model_path: str | None = None):
        self.model_path = model_path
        self.base_url = "http://localhost:8081"  # llama.cpp server

    async def chat(self, messages: list[dict], system: str | None = None) -> str:
        """Send chat request to local model."""
        # Format messages for local model
        prompt = self._format_prompt(messages, system)
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(
                    f"{self.base_url}/completion",
                    json={"prompt": prompt, "n_predict": 2048},
                    timeout=120.0
                )
                response.raise_for_status()
                data = response.json()
                return data.get("content", "").strip()
            except httpx.ConnectError:
                return "[离线模式] 本地模型未运行，请切换到效率模式"

    def _format_prompt(self, messages: list[dict], system: str | None) -> str:
        """Format messages into prompt string."""
        parts = []
        if system:
            parts.append(f"System: {system}")
        for m in messages:
            role = m.get("role", "user")
            content = m.get("content", "")
            parts.append(f"{role.capitalize()}: {content}")
        parts.append("Assistant:")
        return "\n".join(parts)


class ModeController:
    """
    Mode controller for efficiency/privacy mode switching.
    Automatically degrades to local model when offline.
    """

    def __init__(self):
        self.mode: Mode = "efficiency"
        self.cloud = CloudClient()
        self.local = LocalClient()
        self._check_connectivity()

    def _check_connectivity(self):
        """Check if cloud is accessible."""
        import socket
        try:
            socket.create_connection(("api.anthropic.com", 443), timeout=5)
            self.mode = "efficiency"
        except OSError:
            self.mode = "privacy"

    def switch_mode(self, mode: Mode):
        """Manually switch mode."""
        self.mode = mode

    async def chat(self, messages: list[dict], system: str | None = None) -> str:
        """Chat using appropriate mode."""
        if self.mode == "efficiency":
            try:
                return await self.cloud.chat(messages, system)
            except Exception as e:
                print(f"Cloud failed, switching to privacy: {e}")
                self.mode = "privacy"
                return await self.local.chat(messages, system)
        else:
            return await self.local.chat(messages, system)

    def get_status(self) -> dict:
        """Get current mode status."""
        return {
            "mode": self.mode,
            "model": self.cloud.model if self.mode == "efficiency" else "local"
        }
