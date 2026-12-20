"""Analytics Agent API routes."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional

from backend.agents.analytics_agent import AnalyticsAgent

router = APIRouter(prefix="/analytics", tags=["analytics"])

analytics_agent = AnalyticsAgent("analytics")


class AnalyticsRequest(BaseModel):
    project_id: str
    platform: str = "unknown"
    metrics: Dict[str, Any] = {}


@router.post("/", response_model=Dict[str, Any])
async def collect_analytics(request: AnalyticsRequest):
    """Collect analytics data for a project."""
    try:
        result = analytics_agent.run(
            project_id=request.project_id,
            platform=request.platform,
            metrics=request.metrics,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{project_id}", response_model=Dict[str, Any])
async def get_project_analytics(project_id: str):
    """Get analytics for a specific project."""
    result = analytics_agent.get_project_analytics(project_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result


@router.get("/", response_model=Dict[str, Any])
async def get_all_analytics():
    """Get all collected analytics."""
    return {"analytics": analytics_agent.get_all_analytics()}
