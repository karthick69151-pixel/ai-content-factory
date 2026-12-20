"""Publishing Agent - publishes to Instagram Reels and YouTube Shorts."""

import os
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone

from .base_agent import BaseAgent
from ..core.db_helpers import save_agent_task, save_publishing_record, update_project_status

logger = logging.getLogger("content_factory")


class PublishingAgent(BaseAgent):
    """Publishing Agent - publishes approved content to social platforms."""

    SUPPORTED_PLATFORMS = ["instagram_reels", "youtube_shorts"]

    def __init__(self, agent_name: str = "publishing", provider: str = None):
        super().__init__(agent_name, provider)
        # Never store passwords - use OAuth tokens only
        self.oauth_tokens: Dict[str, str] = {}
        self._published: Dict[str, Dict[str, Any]] = {}

    def execute(self, **kwargs) -> Dict[str, Any]:
        """Publish content to platform.

        Required kwargs:
            - project_id: Project identifier
            - platform: Target platform ("instagram_reels" or "youtube_shorts")
            - video_path: Path to video file
            - approval_id: Reference to approval record
            - caption: Caption text
            - scheduled_at: Optional scheduled publish time

        Returns:
            Publishing status
        """
        project_id = kwargs.get("project_id", "unknown")
        platform = kwargs.get("platform", "instagram_reels")
        video_path = kwargs.get("video_path", None)
        approval_id = kwargs.get("approval_id", None)
        caption = kwargs.get("caption", "")
        scheduled_at = kwargs.get("scheduled_at", None)

        if platform not in self.SUPPORTED_PLATFORMS:
            return {
                "status": "failed",
                "error": f"Platform '{platform}' not supported",
                "supported_platforms": self.SUPPORTED_PLATFORMS,
            }

        # Safety: Never publish without approval
        if not approval_id:
            return {
                "status": "blocked",
                "error": "Publishing blocked - no approval record found",
                "message": "Content must be approved before publishing",
            }

        # Check if OAuth token exists for platform
        token = self.oauth_tokens.get(platform)
        if not token:
            return {
                "status": "awaiting_oauth",
                "message": f"OAuth authentication required for {platform}",
                "platform": platform,
                "auth_url": f"/auth/{platform}/login",
            }

        # In production, this would call platform APIs
        now = datetime.now(timezone.utc)
        result = {
            "status": "published",
            "platform": platform,
            "project_id": project_id,
            "video_path": video_path,
            "caption": caption,
            "published_at": now.isoformat(),
            "platform_media_id": f"placeholder_{platform}_{project_id}",
            "metadata": {
                "approval_id": approval_id,
                "scheduled_at": scheduled_at,
                "publishing_via": "placeholder_api",
            },
        }

        # Store in-memory
        self._published[project_id] = result

        # Persist to database (only when project_id is a valid integer DB ID)
        if str(project_id).isdigit():
            db = None
            try:
                from ..core.database import SessionLocal
                db = SessionLocal()
                save_publishing_record(
                    db,
                    project_id=project_id,
                    platform=platform,
                    status="published",
                    video_path=video_path,
                    caption=caption,
                    approval_id=approval_id,
                    platform_media_id=result["platform_media_id"],
                    published_at=now,
                )
                update_project_status(db, int(project_id), "published", video_path=video_path)
            except Exception as e:
                logger.warning(f"Failed to persist publishing task: {e}")
            finally:
                if db is not None:
                    db.close()

        return result

    def get_auth_url(self, platform: str, redirect_uri: str = None) -> str:
        """Get OAuth authorization URL for platform."""
        from urllib.parse import quote
        encoded_redirect = quote(redirect_uri or "", safe="")
        if platform == "instagram_reels":
            return f"https://api.instagram.com/oauth/authorize?client_id=YOUR_CLIENT_ID&redirect_uri={encoded_redirect}&scope=user_profile,media_publish&response_type=code"
        elif platform == "youtube_shorts":
            return f"https://accounts.google.com/o/oauth2/v2/auth?client_id=YOUR_CLIENT_ID&redirect_uri={encoded_redirect}&scope=https://www.googleapis.com/auth/youtube.upload&response_type=code&access_type=offline"
        return ""

    def set_oauth_token(self, platform: str, token: str):
        """Set OAuth token for platform (never stores passwords)."""
        self.oauth_tokens[platform] = token

    def get_published_status(self, project_id: str) -> Optional[Dict[str, Any]]:
        """Get the publishing status for a project."""
        return self._published.get(project_id)
