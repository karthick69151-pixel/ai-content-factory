"""Additional unit tests for upgraded components."""

import os
import sys
import unittest
from unittest.mock import patch, MagicMock, PropertyMock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.services.ai_provider import CircuitBreaker, AIProvider
from backend.core.logging_config import setup_logging, app_logger
from backend.core.config import validate_config, Settings


class TestCircuitBreaker(unittest.TestCase):
    """Test the CircuitBreaker class."""

    def test_closed_state_allows_attempts(self):
        cb = CircuitBreaker(failure_threshold=3, timeout=30.0)
        self.assertTrue(cb.can_attempt())
        self.assertEqual(cb.state, "closed")

    def test_record_failure_opens_circuit(self):
        cb = CircuitBreaker(failure_threshold=2, timeout=30.0)
        cb.record_failure()
        self.assertEqual(cb.state, "closed")
        self.assertTrue(cb.can_attempt())
        cb.record_failure()
        self.assertEqual(cb.state, "open")
        self.assertFalse(cb.can_attempt())

    def test_record_success_resets_circuit(self):
        cb = CircuitBreaker(failure_threshold=2, timeout=30.0)
        cb.record_failure()
        cb.record_failure()
        self.assertEqual(cb.state, "open")
        cb.record_success()
        self.assertEqual(cb.state, "closed")
        self.assertEqual(cb.failures, 0)

    def test_half_open_after_timeout(self):
        cb = CircuitBreaker(failure_threshold=1, timeout=0.1)
        cb.record_failure()
        self.assertEqual(cb.state, "open")
        self.assertFalse(cb.can_attempt())
        # Wait for timeout
        import time
        time.sleep(0.15)
        self.assertTrue(cb.can_attempt())
        self.assertEqual(cb.state, "half-open")


class TestAIProviderPlaceholder(unittest.TestCase):
    """Test AIProvider placeholder behavior without real API key."""

    def test_not_available_without_key(self):
        with patch.dict(os.environ, {"GOOGLE_API_KEY": ""}, clear=False):
            provider = AIProvider(provider="gemini", model="gemini-flash-latest")
            self.assertFalse(provider.is_available())

    def test_generate_text_placeholder_when_unavailable(self):
        provider = AIProvider(provider="gemini", model="gemini-flash-latest")
        provider._available = False
        result = provider.generate_text("Hello", temperature=0.5)
        self.assertEqual(result["via"], "placeholder")
        self.assertEqual(result["text"], "")
        self.assertEqual(result["provider"], "gemini")
        self.assertEqual(result["model"], "gemini-flash-latest")

    def test_circuit_breaker_blocks_calls(self):
        provider = AIProvider(provider="gemini", model="gemini-flash-latest")
        provider._available = True
        provider._circuit_breaker.record_failure()
        provider._circuit_breaker.record_failure()
        provider._circuit_breaker.record_failure()
        self.assertEqual(provider._circuit_breaker.state, "open")
        result = provider.generate_text("Hello")
        self.assertEqual(result["via"], "placeholder")
        self.assertEqual(result["error"], "Circuit breaker open")


class TestLoggingConfig(unittest.TestCase):
    """Test logging configuration."""

    def test_setup_logging_returns_logger(self):
        logger = setup_logging(level="DEBUG")
        self.assertIsNotNone(logger)
        self.assertEqual(len(logger.handlers), 2)  # console + file

    def test_app_logger_exists(self):
        self.assertIsNotNone(app_logger)
        self.assertEqual(app_logger.name, "content_factory")


class TestConfigValidation(unittest.TestCase):
    """Test configuration validation."""

    def test_validate_config_returns_list(self):
        issues = validate_config()
        self.assertIsInstance(issues, list)

    def test_settings_defaults(self):
        settings = Settings()
        self.assertEqual(settings.DEFAULT_AI_PROVIDER, "gemini")
        self.assertEqual(settings.GEMINI_MODEL, "gemini-flash-latest")
        self.assertEqual(settings.AI_GENERATION_TIMEOUT, 8)
        self.assertIn("en", settings.DEFAULT_LANGUAGES)
        self.assertIn("instagram", settings.SUPPORTED_PLATFORMS)
        self.assertIn("technology", settings.SUPPORTED_NICHES)
        self.assertTrue(settings.NEVER_PUBLISH_WITHOUT_APPROVAL)
        self.assertTrue(settings.NEVER_OVERWRITE_ORIGINALS)
        self.assertTrue(settings.REQUIRE_APPROVAL_RENEWAL)


class TestDatabaseHelpers(unittest.TestCase):
    """Test database helper functions."""

    def test_get_or_create_project(self):
        from backend.core.database import SessionLocal
        from backend.core.db_helpers import get_or_create_project, save_agent_task

        db = SessionLocal()
        try:
            # Create a new project
            project = get_or_create_project(
                db, title="Test Project", niche="technology", language="en"
            )
            self.assertIsNotNone(project.id)
            self.assertEqual(project.title, "Test Project")
            self.assertEqual(project.status, "researching")

            # Retrieve existing project
            project2 = get_or_create_project(db, project_id=str(project.id))
            self.assertEqual(project.id, project2.id)

            # Save an agent task
            task = save_agent_task(
                db,
                project_id=project.id,
                agent_name="research",
                input_data={"niche": "technology"},
                output_data={"status": "completed"},
                task_status="completed",
            )
            self.assertIsNotNone(task.id)
            self.assertEqual(task.agent_name, "research")
        finally:
            db.close()

    def test_update_project_status(self):
        from backend.core.database import SessionLocal
        from backend.core.db_helpers import get_or_create_project, update_project_status

        db = SessionLocal()
        try:
            project = get_or_create_project(
                db, title="Status Test", niche="education", language="hi"
            )
            updated = update_project_status(db, project.id, "approved")
            self.assertIsNotNone(updated)
            self.assertEqual(updated.status, "approved")

            # Update with script
            updated2 = update_project_status(
                db, project.id, "published", script="# Test Script"
            )
            self.assertEqual(updated2.script, "# Test Script")
        finally:
            db.close()


class TestApprovalAndPublishingAgents(unittest.TestCase):
    """Test ApprovalAgent and PublishingAgent core logic."""

    def test_approval_agent_execute_returns_pending(self):
        from backend.agents.approval_agent import ApprovalAgent
        agent = ApprovalAgent("test_approval")
        result = agent.execute(project_id="test123", content={}, requires_renewal=True)
        self.assertEqual(result["status"], "pending")
        self.assertTrue(result["requires_human_approval"])
        self.assertEqual(result["project_id"], "test123")

    def test_approval_agent_approve(self):
        from backend.agents.approval_agent import ApprovalAgent
        agent = ApprovalAgent("test_approval")
        result = agent.approve(project_id="test123", approved_by="user1", notes="Good")
        self.assertEqual(result["status"], "approved")
        self.assertEqual(result["approved_by"], "user1")
        self.assertIsNotNone(result["approved_at"])

    def test_approval_agent_reject(self):
        from backend.agents.approval_agent import ApprovalAgent
        agent = ApprovalAgent("test_approval")
        result = agent.reject(
            project_id="test123", rejected_by="user1", reason="Low quality"
        )
        self.assertEqual(result["status"], "rejected")
        self.assertEqual(result["rejected_by"], "user1")
        self.assertEqual(result["reason"], "Low quality")
        self.assertIsNotNone(result["rejected_at"])

    def test_publishing_agent_unsupported_platform(self):
        from backend.agents.publishing_agent import PublishingAgent
        agent = PublishingAgent("test_publishing")
        result = agent.execute(
            project_id="test123",
            platform="tiktok",
            approval_id="approval1",
        )
        self.assertEqual(result["status"], "failed")
        self.assertIn("not supported", result["error"])

    def test_publishing_agent_blocked_without_approval(self):
        from backend.agents.publishing_agent import PublishingAgent
        agent = PublishingAgent("test_publishing")
        result = agent.execute(
            project_id="test123",
            platform="instagram_reels",
            approval_id=None,
        )
        self.assertEqual(result["status"], "blocked")
        self.assertIn("approval", result["error"].lower())

    def test_publishing_agent_awaiting_oauth(self):
        from backend.agents.publishing_agent import PublishingAgent
        agent = PublishingAgent("test_publishing")
        result = agent.execute(
            project_id="test123",
            platform="instagram_reels",
            approval_id="approval1",
        )
        self.assertEqual(result["status"], "awaiting_oauth")
        self.assertIn("auth_url", result)


class TestMultiProviderAIAndCache(unittest.TestCase):
    """Test multi-provider support, TTL cache, and fallback chain."""

    def test_configured_providers_keys(self):
        with patch.dict(
            os.environ,
            {
                "GOOGLE_API_KEY": "real-google-key",
                "OPENROUTER_API_KEY": "",
                "OPENAI_API_KEY": "your_api_key_here",
            },
            clear=False,
        ):
            status = AIProvider.configured_providers()
            self.assertTrue(status["gemini"])
            self.assertFalse(status["openrouter"])
            self.assertFalse(status["openai"])

    def test_response_cache_hit(self):
        from backend.services.ai_provider import _response_cache

        _response_cache.clear()
        provider = AIProvider(provider="gemini", model="gemini-flash-latest", use_cache=True)
        provider._available = True
        with patch.object(
            provider,
            "_call_provider",
            return_value={"text": "cached hello", "provider": "gemini", "model": "gemini-flash-latest", "via": "real"},
        ) as mock_call:
            r1 = provider.generate_text("Say hi")
            r2 = provider.generate_text("Say hi")
            self.assertEqual(r1["text"], "cached hello")
            self.assertEqual(r2["text"], "cached hello")
            self.assertTrue(r2.get("cached"))
            self.assertEqual(mock_call.call_count, 1)

    def test_fallback_provider_used_on_failure(self):
        from backend.services.ai_provider import _response_cache

        _response_cache.clear()
        provider = AIProvider(provider="gemini", model="gemini-flash-latest", use_cache=False)
        provider._available = True

        def fake_call(prov, model, api_key, prompt, temperature, max_output_tokens):
            if prov == "gemini":
                return {"text": "", "provider": prov, "model": model, "via": "placeholder", "error": "timeout"}
            return {"text": "from openrouter", "provider": prov, "model": model, "via": "real"}

        with patch.dict(os.environ, {"OPENROUTER_API_KEY": "real-or-key"}, clear=False):
            with patch.object(provider, "_call_provider", side_effect=fake_call):
                result = provider.generate_text("Hello", fallback_providers=["openrouter"])
                self.assertEqual(result["via"], "real")
                self.assertEqual(result["provider"], "openrouter")
                self.assertEqual(result["fallback_from"], "gemini")


if __name__ == "__main__":
    unittest.main()
