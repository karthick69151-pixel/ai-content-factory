"""Main FastAPI application for AI Content Factory."""

from contextlib import asynccontextmanager
import shutil

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from backend.core.config import settings, app_logger
from backend.core.database import create_tables, engine
from sqlalchemy import inspect, text


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application startup and shutdown."""
    app_logger.info("Starting AI Content Factory backend...")
    create_tables()
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    app_logger.info(f"Database tables ready: {tables}")
    app_logger.info("Backend startup complete")
    yield
    app_logger.info("Shutting down AI Content Factory backend...")


app = FastAPI(
    title="Professional AI Content Factory",
    description="AI-powered content factory for social media videos (Instagram Reels & YouTube Shorts)",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Import and include API routers
from backend.api.v1 import research, verification, scripts, translations, videos, audio, quality, approval, publishing, analytics, projects

app.include_router(research.router)
app.include_router(verification.router)
app.include_router(scripts.router)
app.include_router(translations.router)
app.include_router(videos.router)
app.include_router(audio.router)
app.include_router(quality.router)
app.include_router(approval.router)
app.include_router(publishing.router)
app.include_router(analytics.router)
app.include_router(projects.router)


@app.get("/", tags=["root"])
def root():
    """Root endpoint returning welcome message."""
    return {
        "message": "AI Content Factory API",
        "version": "2.0.0",
        "status": "operational",
        "agents": [
            "research", "verification", "script_writer", "translation",
            "video_production", "audio", "quality_control", "approval",
            "publishing", "analytics",
        ],
        "features": {
            "real_ai": True,
            "database_persistence": True,
            "approval_workflow": True,
            "never_overwrite_originals": settings.NEVER_OVERWRITE_ORIGINALS,
            "never_publish_without_approval": settings.NEVER_PUBLISH_WITHOUT_APPROVAL,
        },
    }


@app.get("/health", tags=["health"])
def health_check():
    """Enhanced health check with dependency status."""
    from backend.services.ai_provider import AIProvider

    ai = AIProvider()
    db_healthy = False
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
            db_healthy = True
    except Exception as e:
        app_logger.error(f"Database health check failed: {e}")

    ffmpeg_available = shutil.which("ffmpeg") is not None

    return {
        "status": "healthy" if db_healthy else "degraded",
        "version": "2.0.0",
        "services": {
            "database": "healthy" if db_healthy else "unhealthy",
            "ai_provider": "available" if ai.is_available() else "placeholder",
            "ffmpeg": "available" if ffmpeg_available else "not_found",
        },
        "config": {
            "ai_provider": settings.DEFAULT_AI_PROVIDER,
            "ai_model": settings.GEMINI_MODEL,
            "never_publish_without_approval": settings.NEVER_PUBLISH_WITHOUT_APPROVAL,
            "never_overwrite_originals": settings.NEVER_OVERWRITE_ORIGINALS,
        },
    }


@app.get("/api/status", tags=["status"])
def system_status():
    """Detailed system diagnostics for the dashboard."""
    from backend.services.ai_provider import AIProvider
    from backend.core.database import (
        SessionLocal,
        ContentProject,
        AgentTask,
        ApprovalRecord,
        PublishingRecord,
    )

    counts = {"projects": 0, "tasks": 0, "approvals": 0, "publications": 0}
    db_healthy = False
    db = SessionLocal()
    try:
        counts["projects"] = db.query(ContentProject).count()
        counts["tasks"] = db.query(AgentTask).count()
        counts["approvals"] = db.query(ApprovalRecord).count()
        counts["publications"] = db.query(PublishingRecord).count()
        db_healthy = True
    except Exception as e:
        app_logger.error(f"Status DB query failed: {e}")
    finally:
        db.close()

    return {
        "status": "operational" if db_healthy else "degraded",
        "version": "2.0.0",
        "database": {"healthy": db_healthy, "counts": counts},
        "ai_providers": {
            "default": settings.DEFAULT_AI_PROVIDER,
            "configured": AIProvider.configured_providers(),
        },
        "ffmpeg": {"available": shutil.which("ffmpeg") is not None},
        "safety": {
            "never_publish_without_approval": settings.NEVER_PUBLISH_WITHOUT_APPROVAL,
            "never_overwrite_originals": settings.NEVER_OVERWRITE_ORIGINALS,
            "require_approval_renewal": settings.REQUIRE_APPROVAL_RENEWAL,
        },
    }


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler with structured error responses."""
    app_logger.error(f"Unhandled error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "internal_server_error",
            "message": str(exc),
            "type": type(exc).__name__,
        },
    )
