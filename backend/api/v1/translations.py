"""Translation Agent API routes."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional

from backend.agents.translation_agent import TranslationAgent

router = APIRouter(prefix="/translate", tags=["translation"])

translation_agent = TranslationAgent("translation")


class TranslationRequest(BaseModel):
    source_text: str
    target_language: str = "en"
    source_language: str = "en"
    preserve_tone: bool = True
    project_id: Optional[str] = None


@router.post("/", response_model=Dict[str, Any])
async def run_translation(request: TranslationRequest):
    """Run Translation Agent to translate script."""
    try:
        result = translation_agent.run(
            source_text=request.source_text,
            target_language=request.target_language,
            source_language=request.source_language,
            preserve_tone=request.preserve_tone,
            project_id=request.project_id,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/languages")
async def get_languages():
    """Get supported languages."""
    return {"languages": translation_agent.get_supported_languages()}
