"""Script Writer Agent API routes."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional

from backend.agents.script_writer_agent import ScriptWriterAgent

router = APIRouter(prefix="/script-writer", tags=["script-writer"])

script_writer_agent = ScriptWriterAgent("script_writer")


class ScriptWriterRequest(BaseModel):
    verified_facts: Dict[str, Any]
    niche: str = "technology"
    language: str = "en"
    video_format: str = "instagram_reels"
    tone: str = "educational"
    project_id: Optional[str] = None


@router.post("/", response_model=Dict[str, Any])
async def run_script_writer(request: ScriptWriterRequest):
    """Run Script Writer Agent to create video script."""
    try:
        result = script_writer_agent.run(
            verified_facts=request.verified_facts,
            niche=request.niche,
            language=request.language,
            video_format=request.video_format,
            tone=request.tone,
            project_id=request.project_id,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
