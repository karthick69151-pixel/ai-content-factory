"""Approval Agent API routes."""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List, Optional

from backend.agents.approval_agent import ApprovalAgent

router = APIRouter(prefix="/approval", tags=["approval"])

approval_agent = ApprovalAgent("approval")


class ApprovalRequest(BaseModel):
    project_id: str
    content: Dict[str, Any] = {}
    requires_renewal: bool = True


class ApproveRequest(BaseModel):
    project_id: str
    approved_by: str
    notes: Optional[str] = None


class RejectRequest(BaseModel):
    project_id: str
    rejected_by: str
    reason: str


@router.post("/", response_model=Dict[str, Any])
async def request_approval(request: ApprovalRequest):
    """Request human approval for content."""
    try:
        result = approval_agent.run(
            project_id=request.project_id,
            content=request.content,
            requires_renewal=request.requires_renewal,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/approve", response_model=Dict[str, Any])
async def approve_content(request: ApproveRequest):
    """Approve content for publishing."""
    try:
        result = approval_agent.approve(
            project_id=request.project_id,
            approved_by=request.approved_by,
            notes=request.notes,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/reject", response_model=Dict[str, Any])
async def reject_content(request: RejectRequest):
    """Reject content."""
    try:
        result = approval_agent.reject(
            project_id=request.project_id,
            rejected_by=request.rejected_by,
            reason=request.reason,
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
