"""Video Production Agent API routes."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional

from backend.agents.video_production_agent import VideoProductionAgent

router = APIRouter(prefix="/video", tags=["video"])

video_agent = VideoProductionAgent("video_production")


class VideoRequest(BaseModel):
    script: Dict[str, Any]
    project_id: str
    platform: str = "instagram_reels"
    language: str = "en"
    audio_path: Optional[str] = None


@router.post("/", response_model=Dict[str, Any])
async def run_video_production(request: VideoRequest):
    """Run Video Production Agent to create video."""
    try:
        result = video_agent.run(
            script=request.script,
            project_id=request.project_id,
            platform=request.platform,
            language=request.language,
            audio_path=request.audio_path,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/formats")
async def get_formats():
    """Get supported video formats and platforms."""
    return {
        "platforms": ["instagram_reels", "youtube_shorts"],
        "formats": ["mp4", "mov"],
        "resolutions": ["1080p", "720p"],
    }
