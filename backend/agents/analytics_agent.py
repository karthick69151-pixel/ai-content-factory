"""Analytics Agent - collects and analyzes performance data."""

import os
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone, timedelta

from .base_agent import BaseAgent
from ..services.ai_provider import AIProvider
from ..core.db_helpers import save_agent_task

logger = logging.getLogger(__name__)


class AnalyticsAgent(BaseAgent):
    """Analytics Agent - tracks content performance metrics."""

    def __init__(self, agent_name: str = "analytics", provider: str = None):
        super().__init__(agent_name, provider)
        self.ai = AIProvider(provider=self.provider, model=self.model)
        self.metrics: Dict[str, Any] = {}

    def execute(self, **kwargs) -> Dict[str, Any]:
        """Collect and analyze performance data.

        Required kwargs:
            - project_id: Project identifier
            - platform: Platform where content was published
            - metrics: Optional metrics dict (views, likes, etc.)

        Returns:
            Analytics report with insights
        """
        project_id = kwargs.get("project_id", "unknown")
        platform = kwargs.get("platform", "unknown")
        metrics = kwargs.get("metrics", {})

        # Store metrics
        self.metrics[project_id] = {
            "platform": platform,
            "metrics": metrics,
            "collected_at": datetime.now(timezone.utc).isoformat(),
        }

        views = metrics.get("views", 0)
        likes = metrics.get("likes", 0)
        shares = metrics.get("shares", 0)
        comments = metrics.get("comments", 0)

        engagement_rate = 0.0
        if views > 0:
            engagement_rate = ((likes + shares + comments) / views) * 100

        result = {
            "project_id": project_id,
            "platform": platform,
            "metrics": metrics,
            "engagement_rate": round(engagement_rate, 2),
            "insights": [
                f"Content published on {platform}",
                f"Total views: {views}",
                f"Engagement rate: {engagement_rate:.2f}%",
            ],
            "recommendations": [
                "Post consistently for better reach",
                "Engage with comments to boost algorithm",
                "Use trending hashtags for discoverability",
            ],
            "metadata": {
                "collected_at": datetime.now(timezone.utc).isoformat(),
                "analytics_via": "placeholder",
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
                agent_name="analytics",
                input_data={"platform": platform, "metrics": metrics},
                output_data=result,
                task_status="completed",
            )
            db.close()
        except Exception as e:
            logger.warning(f"Failed to persist analytics task: {e}")

        return result

    def get_project_analytics(self, project_id: str) -> Dict[str, Any]:
        """Get analytics for a specific project."""
        return self.metrics.get(project_id, {"error": "No analytics data found"})

    def get_all_analytics(self) -> Dict[str, Any]:
        """Get all collected analytics."""
        return self.metrics
