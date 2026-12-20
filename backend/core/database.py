from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, JSON, create_engine, Index
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime, timezone

from .config import DATABASE_URL

Base = declarative_base()

# Database engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def create_tables():
    """Create all database tables."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))


class ContentProject(Base):
    __tablename__ = "content_projects"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True, nullable=False)
    niche = Column(String, index=True)  # technology, education, business, etc.
    language = Column(String, default="en")  # en, ta, hi
    status = Column(String, index=True, default="researching")  # researching, writing, translating, producing, approved, published
    script = Column(Text)
    source_citations = Column(JSON, default=[])
    video_path = Column(String, nullable=True)
    audio_path = Column(String, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        Index("ix_projects_status_created", "status", "created_at"),
    )


class AgentTask(Base):
    __tablename__ = "agent_tasks"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, index=True, nullable=True)
    agent_name = Column(String, index=True)  # research, verification, script_writer, etc.
    task_status = Column(String, default="pending")
    input_data = Column(JSON)
    output_data = Column(JSON)
    error_details = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime, nullable=True)

    __table_args__ = (
        Index("ix_tasks_project_agent", "project_id", "agent_name"),
    )


class ApprovalRecord(Base):
    __tablename__ = "approval_records"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, index=True, nullable=False)
    status = Column(String, default="pending")  # pending, approved, rejected
    approved_by = Column(String, nullable=True)
    approved_at = Column(DateTime, nullable=True)
    rejected_by = Column(String, nullable=True)
    rejected_at = Column(DateTime, nullable=True)
    reason = Column(String, nullable=True)
    notes = Column(String, nullable=True)
    requires_renewal = Column(Boolean, default=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        Index("ix_approvals_project", "project_id"),
    )


class PublishingRecord(Base):
    __tablename__ = "publishing_records"
    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, index=True, nullable=False)
    platform = Column(String, nullable=False)  # instagram_reels, youtube_shorts
    status = Column(String, default="pending")  # pending, published, blocked, failed
    video_path = Column(String, nullable=True)
    caption = Column(String, nullable=True)
    approval_id = Column(String, nullable=True)
    platform_media_id = Column(String, nullable=True)
    published_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        Index("ix_publishing_project_platform", "project_id", "platform"),
    )
