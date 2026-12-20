"""Unit tests for AI Content Factory backend."""

import os
import sys
import json
import unittest
from unittest.mock import patch, MagicMock

# Ensure project root is on path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.services.ai_provider import AIProvider
from backend.agents.base_agent import BaseAgent, cite_source
from backend.agents.research_agent import ResearchAgent
from backend.core.config import Settings


class TestCiteSource(unittest.TestCase):
    """Test the cite_source helper."""

    def test_cite_source_structure(self):
        result = cite_source(
            text="Some claim",
            source_type="knowledge_base",
            source_url="https://example.com",
            claim="test claim",
        )
        self.assertEqual(result["text"], "Some claim")
        self.assertEqual(result["source_type"], "knowledge_base")
        self.assertEqual(result["source_url"], "https://example.com")
        self.assertEqual(result["claim"], "test claim")

    def test_cite_source_optional_fields(self):
        result = cite_source(text="claim", source_type="web")
        self.assertIsNone(result["source_url"])
        self.assertIsNone(result["claim"])


class TestBaseAgent(unittest.TestCase):
    """Test the BaseAgent class."""

    def test_init_sets_provider_and_model(self):
        agent = BaseAgent("test_agent", provider="gemini")
        self.assertEqual(agent.agent_name, "test_agent")
        self.assertEqual(agent.provider, "gemini")
        self.assertIsNotNone(agent.model)

    def test_run_delegates_to_execute(self):
        agent = BaseAgent("test_agent", provider="gemini")
        called = {}

        def fake_execute(**kwargs):
            called["kwargs"] = kwargs
            return {"status": "ok"}

        agent.execute = fake_execute
        result = agent.run(niche="tech", language="en")
        self.assertEqual(result, {"status": "ok"})
        self.assertEqual(called["kwargs"], {"niche": "tech", "language": "en"})


class TestSettings(unittest.TestCase):
    """Test configuration settings."""

    def test_default_settings(self):
        settings = Settings()
        self.assertEqual(settings.DEFAULT_AI_PROVIDER, "gemini")
        self.assertIn("en", settings.DEFAULT_LANGUAGES)
        self.assertIn("ta", settings.DEFAULT_LANGUAGES)
        self.assertIn("hi", settings.DEFAULT_LANGUAGES)
        self.assertIn("instagram", settings.SUPPORTED_PLATFORMS)
        self.assertIn("youtube", settings.SUPPORTED_PLATFORMS)

    def test_settings_singleton(self):
        s1 = Settings()
        s2 = Settings()
        self.assertEqual(s1.DEFAULT_AI_PROVIDER, s2.DEFAULT_AI_PROVIDER)


class TestAIProvider(unittest.TestCase):
    """Test the AIProvider class."""

    def test_init_gemini_without_key(self):
        with patch.dict(os.environ, {"GOOGLE_API_KEY": ""}, clear=False):
            provider = AIProvider(provider="gemini", model="gemini-flash-latest")
            self.assertFalse(provider.is_available())

    def test_generate_text_placeholder_when_unavailable(self):
        provider = AIProvider(provider="gemini", model="gemini-flash-latest")
        provider._available = False
        result = provider.generate_text("Hello", temperature=0.5)
        self.assertEqual(result["via"], "placeholder")
        self.assertEqual(result["text"], "")

    def test_generate_text_missing_provider(self):
        provider = AIProvider(provider="openrouter", model="test")
        self.assertFalse(provider.is_available())

    def test_default_model_fallback(self):
        provider = AIProvider(provider="gemini", model=None)
        self.assertEqual(provider.model, "gemini-flash-latest")


class TestResearchAgent(unittest.TestCase):
    """Test the ResearchAgent."""

    def setUp(self):
        self.agent = ResearchAgent("test_research")

    def test_execute_returns_required_fields(self):
        result = self.agent.execute(niche="technology", language="en")
        self.assertEqual(result["agent"], "research")
        self.assertEqual(result["status"], "completed")
        self.assertIn("result", result)
        self.assertIn("confidence", result)
        self.assertIn("sources", result)
        self.assertIn("metadata", result)
        self.assertIsInstance(result["sources"], list)
        self.assertGreaterEqual(len(result["sources"]), 1)

    def test_execute_with_focus(self):
        result = self.agent.execute(niche="technology", language="en", focus="AI")
        self.assertIn("AI", result["result"])
        self.assertEqual(result["metadata"]["focus"], "AI")

    def test_execute_placeholder_when_ai_unavailable(self):
        self.agent.ai._available = False
        result = self.agent.execute(niche="technology", language="en")
        self.assertEqual(result["metadata"]["generated_via"], "placeholder")
        self.assertEqual(result["status"], "completed")


class TestDatabaseModels(unittest.TestCase):
    """Test SQLAlchemy database models."""

    def test_create_tables(self):
        from backend.core.database import create_tables, engine
        create_tables()
        from sqlalchemy import inspect
        inspector = inspect(engine)
        tables = inspector.get_table_names()
        self.assertIn("users", tables)
        self.assertIn("content_projects", tables)
        self.assertIn("agent_tasks", tables)


if __name__ == "__main__":
    unittest.main()
