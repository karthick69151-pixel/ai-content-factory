"""Research Agent API routes."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional

from backend.agents.research_agent import ResearchAgent

router = APIRouter(prefix="/research", tags=["research"])

# Initialize agent
research_agent = ResearchAgent("research")


class ResearchRequest(BaseModel):
    niche: str
    language: str = "en"
    focus: Optional[str] = None
    project_id: Optional[str] = None


class ResearchResponse(BaseModel):
    agent: str
    provider: str
    model: str
    status: str
    execution_time: float
    result: Any
    confidence: float
    sources: List[Dict[str, Any]]
    topic_angles: List[Dict[str, Any]]
    metadata: Dict[str, Any]


@router.post("/", response_model=ResearchResponse)
async def run_research(request: ResearchRequest):
    """Run Research Agent on a niche topic."""
    try:
        result = research_agent.run(
            niche=request.niche,
            language=request.language,
            focus=request.focus or "",
            project_id=request.project_id,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/niches")
async def get_niches():
    """Get supported content niches."""
    return {
        "niches": [
            "technology",
            "education",
            "business",
            "entertainment",
            "science",
            "lifestyle",
            "finance",
        ]
    }
