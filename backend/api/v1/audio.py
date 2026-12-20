"""Audio Agent API routes."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional

from backend.agents.audio_agent import AudioAgent

router = APIRouter(prefix="/audio", tags=["audio"])

audio_agent = AudioAgent("audio")


class AudioRequest(BaseModel):
    text: str
    language: str = "en"
    voice: str = "female"
    project_id: str


@router.post("/", response_model=Dict[str, Any])
async def run_audio_generation(request: AudioRequest):
    """Run Audio Agent to generate narration."""
    try:
        result = audio_agent.run(
            text=request.text,
            language=request.language,
            voice=request.voice,
            project_id=request.project_id,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/voices")
async def get_voices(language: str = None):
    """Get supported voices."""
    return {"voices": audio_agent.get_supported_voices(language)}
