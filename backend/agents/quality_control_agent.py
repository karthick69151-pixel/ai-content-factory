"""Quality Control Agent - reviews final output quality."""

import os
import logging
import json
from typing import Dict, Any, List, Optional

from .base_agent import BaseAgent
from ..services.ai_provider import AIProvider
from ..core.db_helpers import save_agent_task

logger = logging.getLogger(__name__)


class QualityControlAgent(BaseAgent):
    """Quality Control Agent - reviews technical and content quality."""

    def __init__(self, agent_name: str = "quality_control", provider: str = None):
        super().__init__(agent_name, provider)
        self.ai = AIProvider(provider=self.provider, model=self.model)

    def execute(self, **kwargs) -> Dict[str, Any]:
        """Review final output quality.

        Required kwargs:
            - script: Script data
            - video_path: Path to video file
            - audio_path: Path to audio file
            - project_id: Project identifier

        Returns:
            Quality report with pass/fail status
        """
        script = kwargs.get("script", {})
        video_path = kwargs.get("video_path", None)
        audio_path = kwargs.get("audio_path", None)
        project_id = kwargs.get("project_id", "unknown")

        issues = []
        warnings = []
        passed = True

        # Check script quality
        if not script.get("title"):
            issues.append("Missing video title")
            passed = False

        if not script.get("narration"):
            issues.append("Missing narration text")
            passed = False

        scenes = script.get("scenes", [])
        if len(scenes) < 2:
            warnings.append("Few scenes - video may be too short")
        if len(scenes) > 10:
            warnings.append("Many scenes - video may be too long for short format")

        # Check video file
        if video_path:
            import os as _os
            if not _os.path.exists(video_path):
                issues.append(f"Video file not found: {video_path}")
                passed = False
        else:
            warnings.append("No video path provided")

        # Check audio file
        if audio_path:
            import os as _os2
            if not _os2.path.exists(audio_path):
                issues.append(f"Audio file not found: {audio_path}")
                passed = False
        else:
            warnings.append("No audio path provided")

        # Check source citations
        source_refs = script.get("source_references", [])
        if len(source_refs) == 0:
            warnings.append("No source references - facts may be unverified")

        # Try real AI quality review
        ai_recommendations = [
            "Ensure all facts have source citations",
            "Keep video under 60 seconds for short-form platforms",
            "Include a clear call-to-action",
        ]

        if self.ai.is_available():
            prompt = (
                f"You are a quality control reviewer for short-form social media video.\n"
                f"Review this script for '{project_id}':\n"
                f"Title: {script.get('title', 'N/A')}\n"
                f"Narration: {script.get('narration', 'N/A')[:500]}\n"
                f"Scenes: {len(scenes)}\n"
                f"Source references: {len(source_refs)}\n"
                f"Video file provided: {bool(video_path)}\n"
                f"Audio file provided: {bool(audio_path)}\n\n"
                "Return JSON with keys: passed (bool), issues (list of strings), warnings (list of strings), "
                "recommendations (list of strings), quality_score (0.0-1.0). Be strict but fair."
            )
            ai_result = self.ai.generate_text(prompt, temperature=0.3, max_output_tokens=800)

            if ai_result["via"] == "real" and ai_result.get("text"):
                try:
                    parsed = json.loads(ai_result["text"])
                    issues = parsed.get("issues", issues)
                    warnings = parsed.get("warnings", warnings)
                    ai_recommendations = parsed.get("recommendations", ai_recommendations)
                    ai_score = float(parsed.get("quality_score", 0.0))
                    passed = len(issues) == 0
                    quality_score = max(0.0, min(1.0, ai_score))
                except (json.JSONDecodeError, ValueError, TypeError) as e:
                    logger.warning(f"Could not parse AI quality output: {e}")
                    quality_score = 1.0 - (len(issues) * 0.3) - (len(warnings) * 0.1)
                    quality_score = max(0.0, min(1.0, quality_score))
            else:
                quality_score = 1.0 - (len(issues) * 0.3) - (len(warnings) * 0.1)
                quality_score = max(0.0, min(1.0, quality_score))
        else:
            quality_score = 1.0 - (len(issues) * 0.3) - (len(warnings) * 0.1)
            quality_score = max(0.0, min(1.0, quality_score))

        result = {
            "passed": passed,
            "quality_score": round(quality_score, 2),
            "issues": issues,
            "warnings": warnings,
            "recommendations": ai_recommendations,
            "metadata": {
                "project_id": project_id,
                "issues_count": len(issues),
                "warnings_count": len(warnings),
                "review_via": "ai" if self.ai.is_available() else "automated_checklist",
                "provider": self.ai.provider,
                "model": self.ai.model,
            },
        }

        # Persist the agent task
        try:
            from ..core.database import SessionLocal
            db = SessionLocal()
            save_agent_task(
                db,
                project_id=project_id if project_id != "unknown" else None,
                agent_name="quality_control",
                input_data={"script": script, "video_path": video_path, "audio_path": audio_path},
                output_data=result,
                task_status="completed",
            )
            db.close()
        except Exception as e:
            logger.warning(f"Failed to persist quality_control task: {e}")

        return result
