"""Base agent class for provider-independent AI agents."""

import os
import logging
from typing import Dict, Any

logger = logging.getLogger(__name__)


def cite_source(text: str, source_type: str, source_url: str = None, claim: str = None) -> dict:
    """Create a standardized source citation."""
    return {
        "text": text,
        "source_type": source_type,
        "source_url": source_url,
        "claim": claim,
    }


class BaseAgent:
    """Base class for AI agents with provider independence."""
    
    def __init__(self, agent_name: str, provider: str = None):
        self.agent_name = agent_name
        self.provider = provider or os.getenv("DEFAULT_AI_PROVIDER", "gemini")
        self.model = self._get_default_model()
        logger.info(f"Initializing {self.agent_name} with {self.provider}/{self.model}")
    
    def _get_default_model(self) -> str:
        models = {
            "gemini": os.getenv("GEMINI_MODEL", "gemini-flash-latest"),
            "openrouter": os.getenv("OPENROUTER_MODEL", "anthropic/claude-3.5-sonnet"),
            "openai": os.getenv("OPENAI_MODEL", "gpt-4o"),
        }
        return models.get(self.provider, "gemini-flash-latest")

    def run(self, **kwargs) -> Dict[str, Any]:
        """Execute the agent. Delegates to execute().

        This is the entry point used by API routes and tests. Subclasses
        should implement execute(**kwargs) and return a result dict.
        """
        return self.execute(**kwargs)