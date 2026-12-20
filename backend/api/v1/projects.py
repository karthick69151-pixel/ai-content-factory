"""Projects API routes - lists, creates, and manages content projects."""

from fastapi import APIRouter, Depends, HTTPException
from typing import Dict, Any, List, Optional
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime, timezone

from backend.core.database import SessionLocal, ContentProject, AgentTask

router = APIRouter(prefix="/api", tags=["projects"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class ProjectCreate(BaseModel):
    title: str
    niche: str = "technology"
    language: str = "en"


class ProjectUpdate(BaseModel):
    title: Optional[str] = None
    niche: Optional[str] = None
    language: Optional[str] = None
    status: Optional[str] = None
    script: Optional[str] = None


@router.get("/projects", response_model=Dict[str, Any])
def list_projects(db: Session = Depends(get_db)):
    """List all content projects."""
    projects = db.query(ContentProject).order_by(ContentProject.created_at.desc()).all()
    return {
        "projects": [
            {
                "id": p.id,
                "title": p.title,
                "niche": p.niche,
                "language": p.language,
                "status": p.status,
                "created_at": p.created_at.isoformat() if p.created_at else None,
            }
            for p in projects
        ]
    }


@router.post("/projects", response_model=Dict[str, Any])
def create_project(project: ProjectCreate, db: Session = Depends(get_db)):
    """Create a new content project."""
    db_project = ContentProject(
        title=project.title,
        niche=project.niche,
        language=project.language,
    )
    db.add(db_project)
    db.commit()
    db.refresh(db_project)
    return {
        "project": {
            "id": db_project.id,
            "title": db_project.title,
            "niche": db_project.niche,
            "language": db_project.language,
            "status": db_project.status,
        }
    }


@router.get("/projects/{project_id}", response_model=Dict[str, Any])
def get_project(project_id: int, db: Session = Depends(get_db)):
    """Get a single project by ID."""
    project = db.query(ContentProject).filter(ContentProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    return {
        "project": {
            "id": project.id,
            "title": project.title,
            "niche": project.niche,
            "language": project.language,
            "status": project.status,
            "script": project.script,
            "source_citations": project.source_citations,
            "created_at": project.created_at.isoformat() if project.created_at else None,
        }
    }


@router.put("/projects/{project_id}", response_model=Dict[str, Any])
def update_project(project_id: int, update: ProjectUpdate, db: Session = Depends(get_db)):
    """Update a project's details."""
    project = db.query(ContentProject).filter(ContentProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if update.title is not None:
        project.title = update.title
    if update.niche is not None:
        project.niche = update.niche
    if update.language is not None:
        project.language = update.language
    if update.status is not None:
        project.status = update.status
    if update.script is not None:
        project.script = update.script
    db.commit()
    db.refresh(project)
    return {
        "project": {
            "id": project.id,
            "title": project.title,
            "niche": project.niche,
            "language": project.language,
            "status": project.status,
        }
    }


@router.get("/projects/{project_id}/tasks", response_model=Dict[str, Any])
def get_project_tasks(project_id: int, db: Session = Depends(get_db)):
    """Get all agent tasks for a project."""
    tasks = (
        db.query(AgentTask)
        .filter(AgentTask.project_id == project_id)
        .order_by(AgentTask.created_at.desc())
        .all()
    )
    return {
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
        ]
    }
