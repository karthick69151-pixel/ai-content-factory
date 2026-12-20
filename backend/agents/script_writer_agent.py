"""Script Writer Agent - creates engaging video scripts from verified facts."""

import os
import logging
import json
from typing import Dict, Any, List, Optional

from .base_agent import BaseAgent, cite_source
from ..services.ai_provider import AIProvider
from ..core.db_helpers import save_agent_task

logger = logging.getLogger(__name__)


class ScriptWriterAgent(BaseAgent):
    """Script Writer Agent - creates engaging short-form video scripts."""

    def __init__(self, agent_name: str = "script_writer", provider: str = None):
        super().__init__(agent_name, provider)
        self.ai = AIProvider(provider=self.provider, model=self.model)

    def execute(self, **kwargs) -> Dict[str, Any]:
        """Write a video script based on verified research.

        Required kwargs:
            - verified_facts: Verified claims from Verification Agent
            - niche: Content niche
            - language: Target language
            - video_format: "instagram_reels" or "youtube_shorts"
            - tone: Optional tone description

        Returns:
            Complete video script with source references
        """
        verified_facts = kwargs.get("verified_facts", {})
        niche = kwargs.get("niche", "technology")
        language = kwargs.get("language", "en")
        video_format = kwargs.get("video_format", "instagram_reels")
        tone = kwargs.get("tone", "educational")
        project_id = kwargs.get("project_id", None)

        total_duration = 60 if video_format == "youtube_shorts" else 30

        # Build source references from verified facts
        source_refs = []
        for claim in verified_facts.get("verified_claims", []):
            source_refs.append({
                "claim": claim.get("text", "")[:100],
                "source": claim.get("source_url", "verified_source"),
            })

        # Try real AI script generation
        facts_summary = "\n".join(
            f"- {c.get('text', '')}" for c in verified_facts.get("verified_claims", [])
        ) or "No verified facts provided."

        prompt = (
            f"Write a short-form video script ({total_duration} seconds) for {video_format} about '{niche}' "
            f"in {language}, with a {tone} tone.\n\n"
            f"Verified facts to include:\n{facts_summary}\n\n"
            "Return JSON with keys: title, hook, scenes (list of {scene_number, description, duration, visual_cue, audio_cue}), "
            "narration, cta. Keep total duration under {total_duration} seconds. Make it engaging for short-form video."
        )
        ai_result = self.ai.generate_text(prompt, temperature=0.7, max_output_tokens=1200)

        if ai_result["via"] == "real" and ai_result.get("text"):
            try:
                parsed = json.loads(ai_result["text"])
                scenes = parsed.get("scenes", [])
                if scenes and isinstance(scenes, list) and all("scene_number" in s for s in scenes):
                    remaining = total_duration - sum(s.get("duration", 0) for s in scenes)
                    if remaining > 0 and scenes:
                        scenes[-1]["duration"] = scenes[-1].get("duration", 0) + remaining

                    narration_parts = [s.get("audio_cue", "") for s in scenes if s.get("audio_cue")]
                    narration = " ".join(narration_parts) if narration_parts else parsed.get("narration", "")

                    result = {
                        "title": parsed.get("title", f"{niche.title()} Insights: Key Takeaways"),
                        "hook": parsed.get("hook", f"Did you know there's more to {niche} than meets the eye?"),
                        "scenes": scenes,
                        "narration": narration or parsed.get("narration", f"Welcome to our exploration of {niche}."),
                        "duration_estimates": {
                            "total": total_duration,
                            "scenes": [s.get("duration", 5) for s in scenes],
                        },
                        "source_references": source_refs,
                        "cta": parsed.get("cta", f"Learn more about {niche} and subscribe for regular updates!"),
                        "metadata": {
                            "niche": niche,
                            "language": language,
                            "video_format": video_format,
                            "tone": tone,
                            "generated_via": ai_result["via"],
                            "provider": self.ai.provider,
                            "model": self.ai.model,
                            "project_id": project_id,
                        },
                    }
                else:
                    raise ValueError("Invalid scenes structure from AI")
            except (json.JSONDecodeError, ValueError) as e:
                logger.warning(f"Could not parse AI script output: {e}")
                result = self._build_placeholder_script(
                    niche, language, video_format, tone, total_duration, source_refs, project_id
                )
        else:
            result = self._build_placeholder_script(
                niche, language, video_format, tone, total_duration, source_refs, project_id
            )

        # Persist the agent task
        try:
            from ..core.database import SessionLocal
            db = SessionLocal()
            save_agent_task(
                db,
                project_id=project_id,
                agent_name="script_writer",
                input_data={"verified_facts": verified_facts, "niche": niche, "language": language,
                           "video_format": video_format, "tone": tone},
                output_data=result,
                task_status="completed",
            )
            db.close()
        except Exception as e:
            logger.warning(f"Failed to persist script_writer task: {e}")

        return result

    def _build_placeholder_script(
        self, niche, language, video_format, tone, total_duration, source_refs, project_id
    ) -> Dict[str, Any]:
        """Build a fallback placeholder script."""
        scenes = [
            {
                "scene_number": 1,
                "description": f"Introduction to {niche} - hook the viewer",
                "duration": 5,
                "visual_cue": f"Opening shot showing {niche} topic",
                "audio_cue": "Upbeat background music",
            },
            {
                "scene_number": 2,
                "description": f"Key fact 1 about {niche}",
                "duration": 10,
                "visual_cue": f"Text overlay with {niche} statistic",
                "audio_cue": "Narrator voiceover",
            },
            {
                "scene_number": 3,
                "description": f"Key fact 2 about {niche}",
                "duration": 10,
                "visual_cue": f"Example or demonstration",
                "audio_cue": "Narrator continues",
            },
            {
                "scene_number": 4,
                "description": f"Conclusion and call-to-action",
                "duration": 5,
                "visual_cue": "End screen with channel branding",
                "audio_cue": "Music fades out",
            },
        ]

        remaining = total_duration - sum(s["duration"] for s in scenes)
        if remaining > 0:
            scenes[2]["duration"] += remaining

        narration_parts = [
            f"Welcome to our exploration of {niche}.",
            f"Did you know there's more to {niche} than meets the eye?",
            f"Here are the key insights you need to know about {niche}.",
            f"Learn more about {niche} and subscribe for regular updates!",
        ]
        narration = " ".join(narration_parts)

        return {
            "title": f"{niche.title()} Insights: Key Takeaways",
            "hook": f"Did you know there's more to {niche} than meets the eye?",
            "scenes": scenes,
            "narration": narration,
            "duration_estimates": {
                "total": total_duration,
                "scenes": [s["duration"] for s in scenes],
            },
            "source_references": source_refs,
            "cta": f"Learn more about {niche} and subscribe for regular updates!",
            "metadata": {
                "niche": niche,
                "language": language,
                "video_format": video_format,
                "tone": tone,
                "generated_via": "placeholder_with_template",
                "provider": self.ai.provider,
                "model": self.ai.model,
                "project_id": project_id,
            },
        }
