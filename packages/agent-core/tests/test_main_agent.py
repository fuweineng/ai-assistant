"""Tests for MainAgent and IntentClassifier."""

import pytest
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from main_agent.main_agent import MainAgent, SecurityLayer, ReactStep
from main_agent.intent_classifier import IntentClassifier
from base_agent.base_agent import AgentResult


@pytest.fixture
def agent():
    return MainAgent()


@pytest.fixture
def classifier():
    return IntentClassifier()


class TestIntentClassifier:
    def test_classify_file_intent(self, classifier):
        assert classifier.classify("list files") == "file"

    def test_classify_system_intent(self, classifier):
        assert classifier.classify("check system memory") == "system"

    def test_classify_app_intent(self, classifier):
        assert classifier.classify("launch wechat") == "app"

    def test_classify_browser_intent(self, classifier):
        assert classifier.classify("navigate to github.com") == "browser"

    def test_classify_general_intent(self, classifier):
        assert classifier.classify("hello") == "general"


class TestSecurityLayer:
    def test_allow_safe_commands(self):
        assert SecurityLayer().check("list files").allowed == True

    def test_block_dangerous_commands(self):
        assert SecurityLayer().check("rm -rf /system").allowed == False


class TestReactStep:
    def test_react_step_creation(self):
        step = ReactStep(thought="Test", action="Action", observation="Obs")
        assert step.thought == "Test"


class TestMainAgent:
    @pytest.mark.asyncio
    async def test_run_file_task(self, agent):
        result = await agent.run("list files on desktop")
        assert result["success"] is True
        assert result["intent"] == "file"

    @pytest.mark.asyncio
    async def test_run_system_task(self, agent):
        result = await agent.run("check system info")
        assert result["success"] is True
        assert result["intent"] == "system"

    @pytest.mark.asyncio
    async def test_security_block(self, agent):
        result = await agent.run("rm -rf /system")
        assert result["success"] is False
        assert "High-risk" in result["error"]
