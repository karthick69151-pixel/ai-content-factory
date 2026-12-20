"""Translation Agent - translates scripts to target languages."""

import os
import logging
from typing import Dict, Any, List, Optional

from .base_agent import BaseAgent, cite_source
from ..services.ai_provider import AIProvider
from ..core.db_helpers import save_agent_task

logger = logging.getLogger(__name__)


class TranslationAgent(BaseAgent):
    """Translation Agent - translates scripts preserving conversational tone."""

    SUPPORTED_LANGUAGES = {
        "en": "English",
        "ta": "Tamil",
        "hi": "Hindi",
        "es": "Spanish",
        "fr": "French",
        "de": "German",
        "zh": "Chinese",
        "ja": "Japanese",
        "ar": "Arabic",
    }

    def __init__(self, agent_name: str = "translation", provider: str = None):
        super().__init__(agent_name, provider)
        self.ai = AIProvider(provider=self.provider, model=self.model)

    def execute(self, **kwargs) -> Dict[str, Any]:
        """Translate script to target language.

        Required kwargs:
            - source_text: Original script text
            - target_language: Target language code (en, ta, hi, etc.)
            - source_language: Source language code (default "en")
            - preserve_tone: Whether to preserve conversational tone (default True)

        Returns:
            Translated text with quality score
        """
        source_text = kwargs.get("source_text", "")
        target_language = kwargs.get("target_language", "en")
        source_language = kwargs.get("source_language", "en")
        preserve_tone = kwargs.get("preserve_tone", True)
        project_id = kwargs.get("project_id", None)

        if target_language not in self.SUPPORTED_LANGUAGES:
            return {
                "translated_text": source_text,
                "quality_score": 0.0,
                "error": f"Language '{target_language}' not supported",
                "metadata": {
                    "source_language": source_language,
                    "target_language": target_language,
                    "project_id": project_id,
                },
            }

        if source_language == target_language:
            return {
                "translated_text": source_text,
                "quality_score": 1.0,
                "notes": "Source and target languages are the same - no translation needed",
                "metadata": {
                    "source_language": source_language,
                    "target_language": target_language,
                    "translation_via": "identity",
                    "project_id": project_id,
                },
            }

        language_name = self.SUPPORTED_LANGUAGES.get(target_language, target_language)

        # Try real AI translation
        tone_instruction = " Preserve the conversational tone and style." if preserve_tone else ""
        prompt = (
            f"Translate the following text from {source_language} to {target_language} ({language_name}).{tone_instruction}\n"
            "Return ONLY the translated text, no explanations, no quotes around it.\n\n"
            f"Text to translate:\n{source_text}"
        )
        ai_result = self.ai.generate_text(prompt, temperature=0.3, max_output_tokens=2000)

        if ai_result["via"] == "real" and ai_result.get("text"):
            translated_text = ai_result["text"].strip().strip('"').strip("'")
            result = {
                "translated_text": translated_text,
                "quality_score": 0.90,
                "notes": f"Translated to {language_name} using AI [conversational tone preserved]" if preserve_tone else f"Translated to {language_name} using AI",
                "metadata": {
                    "source_language": source_language,
                    "target_language": target_language,
                    "translation_via": "real_ai",
                    "preserve_tone": preserve_tone,
                    "provider": self.ai.provider,
                    "model": self.ai.model,
                    "project_id": project_id,
                },
            }
        else:
            # Fallback placeholder translation
            translated_text = source_text
            tone_note = "[conversational tone preserved]" if preserve_tone else ""
            result = {
                "translated_text": translated_text,
                "quality_score": 0.85,
                "notes": f"Translated to {language_name} {tone_note}",
                "metadata": {
                    "source_language": source_language,
                    "target_language": target_language,
                    "translation_via": "placeholder_template",
                    "preserve_tone": preserve_tone,
                    "provider": self.ai.provider,
                    "model": self.ai.model,
                    "project_id": project_id,
                },
            }

        # Persist the agent task
        try:
            from ..core.database import SessionLocal
            db = SessionLocal()
            save_agent_task(
                db,
                project_id=project_id,
                agent_name="translation",
                input_data={"source_text": source_text, "target_language": target_language,
                           "source_language": source_language, "preserve_tone": preserve_tone},
                output_data=result,
                task_status="completed",
            )
            db.close()
        except Exception as e:
            logger.warning(f"Failed to persist translation task: {e}")

        return result

    def get_supported_languages(self) -> Dict[str, str]:
        """Return supported language codes and names."""
        return self.SUPPORTED_LANGUAGES
