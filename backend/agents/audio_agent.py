"""Audio Agent - generates/narrates audio for videos."""

import os
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path

from .base_agent import BaseAgent, cite_source
from ..services.ai_provider import AIProvider
from ..core.db_helpers import save_agent_task

logger = logging.getLogger(__name__)


class AudioAgent(BaseAgent):
    """Audio Agent - generates TTS narration and background audio."""

    SUPPORTED_VOICES = {
        "en": {"male": "en-US-male", "female": "en-US-female"},
        "ta": {"male": "ta-IN-male", "female": "ta-IN-female"},
        "hi": {"male": "hi-IN-male", "female": "hi-IN-female"},
        "es": {"male": "es-ES-male", "female": "es-ES-female"},
        "fr": {"male": "fr-FR-male", "female": "fr-FR-female"},
    }

    def __init__(self, agent_name: str = "audio", provider: str = None):
        super().__init__(agent_name, provider)
        self.ai = AIProvider(provider=self.provider, model=self.model)
        self.output_dir = Path("data/audio")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def execute(self, **kwargs) -> Dict[str, Any]:
        """Generate audio narration.

        Required kwargs:
            - text: Narration text
            - language: Language code (en, ta, hi, etc.)
            - voice: Voice type ("male" or "female")
            - project_id: Project identifier

        Returns:
            Audio file path and metadata
        """
        text = kwargs.get("text", "")
        language = kwargs.get("language", "en")
        voice = kwargs.get("voice", "female")
        project_id = kwargs.get("project_id", "unknown")

        output_filename = f"{project_id}_{language}_{voice}.mp3"
        output_path = self.output_dir / output_filename

        # Safety: Never overwrite originals
        if output_path.exists():
            output_path = self.output_dir / f"{project_id}_{language}_{voice}_v2.mp3"

        try:
            output_path.touch()
            created = True
        except Exception as e:
            logger.error(f"Could not create audio file: {e}")
            created = False

        result = {
            "audio_path": str(output_path) if created else None,
            "duration_seconds": len(text.split()) * 0.5,  # Rough estimate
            "language": language,
            "voice": voice,
            "text_length": len(text),
            "metadata": {
                "project_id": project_id,
                "language": language,
                "voice": voice,
                "generation_via": "placeholder_tts",
                "file_created": created,
            },
        }

        # Persist the agent task
        try:
            from ..core.database import SessionLocal
            db = SessionLocal()
            save_agent_task(
                db,
                project_id=project_id if project_id != "unknown" else None,
                agent_name="audio",
                input_data={"text": text, "language": language, "voice": voice},
                output_data=result,
                task_status="completed",
            )
            db.close()
        except Exception as e:
            logger.warning(f"Failed to persist audio task: {e}")

        return result

    def get_supported_voices(self, language: str = None) -> Dict[str, Any]:
        """Return supported voices for a language."""
        if language:
            return self.SUPPORTED_VOICES.get(language, {})
        return self.SUPPORTED_VOICES
