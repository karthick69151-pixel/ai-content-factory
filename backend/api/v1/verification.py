"""Fact Verification Agent API routes."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional

from backend.agents.verification_agent import VerificationAgent

router = APIRouter(prefix="/verify", tags=["verification"])

verification_agent = VerificationAgent("verification")


class VerificationRequest(BaseModel):
    research_output: Dict[str, Any]
    source_citations: List[Dict[str, Any]] = []
    niche: str = "technology"
    language: str = "en"
    project_id: Optional[str] = None


@router.post("/", response_model=Dict[str, Any])
async def run_verification(request: VerificationRequest):
    """Run Fact Verification Agent on research output."""
    try:
        result = verification_agent.run(
            research_output=request.research_output,
            source_citations=request.source_citations,
            niche=request.niche,
            language=request.language,
            project_id=request.project_id,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
