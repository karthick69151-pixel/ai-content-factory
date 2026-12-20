"""Approval Agent - manages human approval workflow."""

import os
import logging
from typing import Dict, Any, List, Optional
from datetime import datetime, timezone

from .base_agent import BaseAgent
from ..core.db_helpers import save_agent_task, save_approval_record, update_project_status

logger = logging.getLogger("content_factory")


class ApprovalAgent(BaseAgent):
    """Approval Agent - requires explicit human approval before publishing."""

    def __init__(self, agent_name: str = "approval", provider: str = None):
        super().__init__(agent_name, provider)
        self._approvals: Dict[str, Dict[str, Any]] = {}

    def execute(self, **kwargs) -> Dict[str, Any]:
        """Manage approval workflow.

        Required kwargs:
            - project_id: Project identifier
            - content: Content ready for approval
            - requires_renewal: Whether approval needs renewal if content changes

        Returns:
            Approval status (pending, approved, rejected)
        """
        project_id = kwargs.get("project_id", "unknown")
        content = kwargs.get("content", {})
        requires_renewal = kwargs.get("requires_renewal", True)

        # Approval agent does NOT auto-approve - it returns pending status
        # requiring human action via the dashboard

        result = {
            "status": "pending",
            "project_id": project_id,
            "requires_human_approval": True,
            "requires_renewal": requires_renewal,
            "message": "Content requires explicit human approval before publishing",
            "approved_at": None,
            "approved_by": None,
            "metadata": {
                "project_id": project_id,
                "approval_via": "human_workflow",
                "created_at": datetime.now(timezone.utc).isoformat(),
            },
        }

        # Store in-memory for quick access
        self._approvals[project_id] = result

        # Persist the agent task
        db = None
        try:
            from ..core.database import SessionLocal
            db = SessionLocal()
            save_agent_task(
                db,
                project_id=int(project_id) if str(project_id).isdigit() else None,
                agent_name="approval",
                input_data={"content": content, "requires_renewal": requires_renewal},
                output_data=result,
                task_status="completed",
            )
        except Exception as e:
            logger.warning(f"Failed to persist approval task: {e}")
        finally:
            if db is not None:
                db.close()

        return result

    def approve(self, project_id: str, approved_by: str, notes: str = None) -> Dict[str, Any]:
        """Record human approval (called from dashboard)."""
        now = datetime.now(timezone.utc)
        result = {
            "status": "approved",
            "project_id": project_id,
            "approved_by": approved_by,
            "approved_at": now.isoformat(),
            "notes": notes,
            "message": "Content approved for publishing",
        }

        # Update in-memory store
        if project_id in self._approvals:
            self._approvals[project_id]["status"] = "approved"
            self._approvals[project_id]["approved_by"] = approved_by
            self._approvals[project_id]["approved_at"] = now.isoformat()
            self._approvals[project_id]["notes"] = notes

        # Persist to database (only when project_id is a valid integer DB ID)
        if str(project_id).isdigit():
            db = None
            try:
                from ..core.database import SessionLocal
                db = SessionLocal()
                save_approval_record(
                    db,
                    project_id=project_id,
                    status="approved",
                    approved_by=approved_by,
                    approved_at=now,
                    notes=notes,
                )
                update_project_status(db, int(project_id), "approved")
            except Exception as e:
                logger.warning(f"Failed to persist approval: {e}")
            finally:
                if db is not None:
                    db.close()

        return result

    def reject(self, project_id: str, rejected_by: str, reason: str) -> Dict[str, Any]:
        """Record human rejection."""
        now = datetime.now(timezone.utc)
        result = {
            "status": "rejected",
            "project_id": project_id,
            "rejected_by": rejected_by,
            "rejected_at": now.isoformat(),
            "reason": reason,
            "message": "Content rejected - requires revision",
        }

        # Update in-memory store
        if project_id in self._approvals:
            self._approvals[project_id]["status"] = "rejected"
            self._approvals[project_id]["rejected_by"] = rejected_by
            self._approvals[project_id]["rejected_at"] = now.isoformat()
            self._approvals[project_id]["reason"] = reason

        # Persist to database (only when project_id is a valid integer DB ID)
        if str(project_id).isdigit():
            db = None
            try:
                from ..core.database import SessionLocal
                db = SessionLocal()
                save_approval_record(
                    db,
                    project_id=project_id,
                    status="rejected",
                    rejected_by=rejected_by,
                    rejected_at=now,
                    reason=reason,
                )
            except Exception as e:
                logger.warning(f"Failed to persist rejection: {e}")
            finally:
                if db is not None:
                    db.close()

        return result

    def get_approval_status(self, project_id: str) -> Optional[Dict[str, Any]]:
        """Get the current approval status for a project."""
        return self._approvals.get(project_id)
