"""Research Agent - Gathers niche information with source citations."""

import os
import json
import logging
from typing import Dict, Any, List, Optional

from .base_agent import BaseAgent, cite_source
from ..services.ai_provider import AIProvider
from ..core.db_helpers import save_agent_task, get_or_create_project

logger = logging.getLogger(__name__)


class ResearchAgent(BaseAgent):
    """Research agent for niche topic research using real AI when available."""

    def __init__(self, agent_name: str = "research", provider: str = None):
        super().__init__(agent_name, provider)
        self.ai = AIProvider(provider=self.provider, model=self.model)

    def execute(self, **kwargs) -> Dict[str, Any]:
        """Execute research on a niche topic."""
        niche = kwargs.get("niche", "")
        language = kwargs.get("language", "en")
        focus = kwargs.get("focus", "")
        project_id = kwargs.get("project_id", None)

        # Persist to database
        db = None
        try:
            from ..core.database import SessionLocal
            db = SessionLocal()
            project = get_or_create_project(
                db, project_id=project_id, title=f"{niche} research", niche=niche, language=language
            )
            project_id_int = project.id
        except Exception as e:
            logger.warning(f"Database error during research: {e}")
            project_id_int = None
        finally:
            if db:
                db.close()

        # Try real AI research first
        prompt = (
            f"Research the '{niche}' content niche for short-form video (Instagram Reels / YouTube Shorts) "
            f"in {language}."
        )
        if focus:
            prompt += f" Focus on: {focus}."
        prompt += (
            " Provide: (1) a concise research summary, (2) 3-5 key topic angles with a one-sentence "
            "description each, (3) 2-3 credible source names or types where this information can be verified. "
            "Return as JSON with keys: summary, topic_angles (list of {title, description}), sources (list of {name, type})."
        )

        ai_result = self.ai.generate_text(prompt, temperature=0.5, max_output_tokens=800)

        if ai_result["via"] == "real" and ai_result.get("text"):
            try:
                parsed = json.loads(ai_result["text"])
                summary = parsed.get("summary", f"Research summary for {niche} niche in {language}")
                topic_angles = parsed.get("topic_angles", [])
                sources_data = parsed.get("sources", [])
            except (json.JSONDecodeError, ValueError):
                summary = ai_result["text"][:500] or f"Research summary for {niche} niche in {language}"
                topic_angles = []
                sources_data = []

            sources = [
                cite_source(
                    text=item.get("name", item.get("title", "Source")),
                    source_type=item.get("type", "ai_generated"),
                    source_url=None,
                    claim=item.get("description", ""),
                )
                for item in sources_data
            ]

            if not sources:
                sources = [
                    cite_source(
                        f"General information about {niche} content creation",
                        "ai_generated",
                        None,
                        f"Overview of {niche} content niche",
                    ),
                    cite_source(
                        f"Key topics and angles for {niche}",
                        "ai_generated",
                        None,
                        f"Important sub-topics for {niche}",
                    ),
                ]

            result = {
                "agent": "research",
                "provider": self.ai.provider,
                "model": self.ai.model,
                "status": "completed",
                "execution_time": 0.0,
                "result": summary,
                "confidence": 0.85,
                "sources": sources,
                "topic_angles": topic_angles,
                "metadata": {
                    "niche": niche,
                    "language": language,
                    "generated_via": ai_result["via"],
                    "requires_verification": True,
                    "focus": focus,
                    "project_id": project_id_int,
                },
            }
        else:
            # Fallback placeholder research
            summary = f"Research summary for {niche} niche in {language}"
            if focus:
                summary += f" with focus on {focus}"

            sources = [
                cite_source(
                    f"General information about {niche} content creation",
                    "knowledge_base",
                    f"general-{niche}",
                    f"Overview of {niche} content niche",
                ),
                cite_source(
                    f"Key topics and angles for {niche}",
                    "knowledge_base",
                    f"topics-{niche}",
                    f"Important sub-topics for {niche}",
                ),
            ]

            result = {
                "agent": "research",
                "provider": self.ai.provider,
                "model": self.ai.model,
                "status": "completed",
                "execution_time": 0.0,
                "result": summary,
                "confidence": 0.85,
                "sources": sources,
                "topic_angles": [],
                "metadata": {
                    "niche": niche,
                    "language": language,
                    "generated_via": "placeholder",
                    "requires_verification": True,
                    "focus": focus,
                    "project_id": project_id_int,
                },
            }

        # Persist the agent task
        try:
            db = SessionLocal()
            save_agent_task(
                db,
                project_id=project_id_int,
                agent_name="research",
                input_data={"niche": niche, "language": language, "focus": focus},
                output_data=result,
                task_status="completed",
            )
            db.close()
        except Exception as e:
            logger.warning(f"Failed to persist research task: {e}")

        return result
