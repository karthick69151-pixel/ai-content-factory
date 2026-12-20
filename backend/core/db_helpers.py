"""Database helpers for persisting agent work."""

import logging
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from backend.core.database import SessionLocal, ContentProject, AgentTask, ApprovalRecord, PublishingRecord

logger = logging.getLogger("content_factory")


def get_db_session() -> Session:
    """Get a new database session."""
    return SessionLocal()


def save_agent_task(
    db: Session,
    project_id: Optional[int],
    agent_name: str,
    input_data: Optional[Dict[str, Any]] = None,
    output_data: Optional[Dict[str, Any]] = None,
    task_status: str = "completed",
    error_details: Optional[str] = None,
) -> AgentTask:
    """Save an agent task record to the database."""
    task = AgentTask(
        project_id=project_id,
        agent_name=agent_name,
        task_status=task_status,
        input_data=input_data,
        output_data=output_data,
        error_details=error_details,
        completed_at=datetime.now(timezone.utc) if task_status in ("completed", "failed") else None,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def get_or_create_project(
    db: Session,
    project_id: Optional[str] = None,
    title: Optional[str] = None,
    niche: Optional[str] = None,
    language: Optional[str] = None,
) -> ContentProject:
    """Get an existing project or create a new one."""
    if project_id:
        try:
            project = db.query(ContentProject).filter(ContentProject.id == int(project_id)).first()
            if project:
                return project
        except (ValueError, TypeError):
            pass

    project = ContentProject(
        title=title or "Untitled Project",
        niche=niche or "technology",
        language=language or "en",
        status="researching",
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def update_project_status(
    db: Session,
    project_id: int,
    status: str,
    script: Optional[str] = None,
    source_citations: Optional[list] = None,
    video_path: Optional[str] = None,
    audio_path: Optional[str] = None,
) -> Optional[ContentProject]:
    """Update a project's status and optional fields."""
    project = db.query(ContentProject).filter(ContentProject.id == project_id).first()
    if not project:
        return None
    project.status = status
    if script is not None:
        project.script = script
    if source_citations is not None:
        project.source_citations = source_citations
    if video_path is not None:
        project.video_path = video_path
    if audio_path is not None:
        project.audio_path = audio_path
    db.commit()
    db.refresh(project)
    return project


def save_approval_record(
    db: Session,
    project_id: str,
    status: str,
    approved_by: Optional[str] = None,
    approved_at: Optional[datetime] = None,
    rejected_by: Optional[str] = None,
    rejected_at: Optional[datetime] = None,
    reason: Optional[str] = None,
    notes: Optional[str] = None,
    requires_renewal: bool = True,
) -> ApprovalRecord:
    """Save or update an approval record."""
    # Check for existing record
    existing = (
        db.query(ApprovalRecord)
        .filter(ApprovalRecord.project_id == int(project_id))
        .first()
    )

    if existing:
        existing.status = status
        if approved_by is not None:
            existing.approved_by = approved_by
        if approved_at is not None:
            existing.approved_at = approved_at
        if rejected_by is not None:
            existing.rejected_by = rejected_by
        if rejected_at is not None:
            existing.rejected_at = rejected_at
        if reason is not None:
            existing.reason = reason
        if notes is not None:
            existing.notes = notes
        existing.requires_renewal = requires_renewal
        db.commit()
        db.refresh(existing)
        return existing

    record = ApprovalRecord(
        project_id=int(project_id),
        status=status,
        approved_by=approved_by,
        approved_at=approved_at,
        rejected_by=rejected_by,
        rejected_at=rejected_at,
        reason=reason,
        notes=notes,
        requires_renewal=requires_renewal,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def save_publishing_record(
    db: Session,
    project_id: str,
    platform: str,
    status: str,
    video_path: Optional[str] = None,
    caption: Optional[str] = None,
    approval_id: Optional[str] = None,
    platform_media_id: Optional[str] = None,
    published_at: Optional[datetime] = None,
) -> PublishingRecord:
    """Save a publishing record."""
    record = PublishingRecord(
        project_id=int(project_id),
        platform=platform,
        status=status,
        video_path=video_path,
        caption=caption,
        approval_id=approval_id,
        platform_media_id=platform_media_id,
        published_at=published_at,
    )
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_project_with_tasks(
    db: Session, project_id: int
) -> Optional[Dict[str, Any]]:
    """Get a project with all its agent tasks."""
    project = db.query(ContentProject).filter(ContentProject.id == project_id).first()
    if not project:
        return None

    tasks = (
        db.query(AgentTask)
        .filter(AgentTask.project_id == project_id)
        .order_by(AgentTask.created_at.desc())
        .all()
    )

    return {
        "project": {
            "id": project.id,
            "title": project.title,
            "niche": project.niche,
            "language": project.language,
            "status": project.status,
            "script": project.script,
            "source_citations": project.source_citations,
            "video_path": project.video_path,
            "audio_path": project.audio_path,
            "created_at": project.created_at.isoformat() if project.created_at else None,
            "updated_at": project.updated_at.isoformat() if project.updated_at else None,
        },
        "tasks": [
            {
                "id": t.id,
                "agent_name": t.agent_name,
                "task_status": t.task_status,
                "input_data": t.input_data,
                "output_data": t.output_data,
                "error_details": t.error_details,
                "created_at": t.created_at.isoformat() if t.created_at else None,
                "completed_at": t.completed_at.isoformat() if t.completed_at else None,
            }
            for t in tasks
        ],
    }
