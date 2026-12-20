"""Quality Control Agent API routes."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional

from backend.agents.quality_control_agent import QualityControlAgent

router = APIRouter(prefix="/quality", tags=["quality"])

quality_agent = QualityControlAgent("quality_control")


class QualityRequest(BaseModel):
    script: Dict[str, Any]
    video_path: Optional[str] = None
    audio_path: Optional[str] = None
    project_id: str


@router.post("/", response_model=Dict[str, Any])
async def run_quality_control(request: QualityRequest):
    """Run Quality Control Agent to review output."""
    try:
        result = quality_agent.run(
            script=request.script,
            video_path=request.video_path,
            audio_path=request.audio_path,
            project_id=request.project_id,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
