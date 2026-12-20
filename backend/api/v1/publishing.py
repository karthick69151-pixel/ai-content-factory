"""Publishing Agent API routes."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional

from backend.agents.publishing_agent import PublishingAgent

router = APIRouter(prefix="/publish", tags=["publishing"])

publishing_agent = PublishingAgent("publishing")


class PublishRequest(BaseModel):
    project_id: str
    platform: str = "instagram_reels"
    video_path: Optional[str] = None
    approval_id: Optional[str] = None
    caption: str = ""
    scheduled_at: Optional[str] = None


class OAuthRequest(BaseModel):
    platform: str
    redirect_uri: str


@router.post("/", response_model=Dict[str, Any])
async def publish_content(request: PublishRequest):
    """Publish content to platform."""
    try:
        result = publishing_agent.run(
            project_id=request.project_id,
            platform=request.platform,
            video_path=request.video_path,
            approval_id=request.approval_id,
            caption=request.caption,
            scheduled_at=request.scheduled_at,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/auth", response_model=Dict[str, str])
async def get_auth_url(request: OAuthRequest):
    """Get OAuth authorization URL for platform."""
    auth_url = publishing_agent.get_auth_url(request.platform, request.redirect_uri)
    return {"auth_url": auth_url}


@router.post("/oauth/token")
async def set_oauth_token(platform: str, token: str):
    """Set OAuth token for platform (never stores passwords)."""
    publishing_agent.set_oauth_token(platform, token)
    return {"status": "success", "message": f"OAuth token set for {platform}"}


@router.get("/platforms")
async def get_platforms():
    """Get supported publishing platforms."""
    return {"platforms": publishing_agent.SUPPORTED_PLATFORMS}
