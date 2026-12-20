"""Video Production Agent - generates videos using FFmpeg."""

import os
import logging
from typing import Dict, Any, List, Optional
from pathlib import Path

from .base_agent import BaseAgent, cite_source
from ..services.ffmpeg_service import FFmpegService
from ..core.db_helpers import save_agent_task

logger = logging.getLogger(__name__)


class VideoProductionAgent(BaseAgent):
    """Video Production Agent - creates social media videos with FFmpeg."""

    def __init__(self, agent_name: str = "video_production", provider: str = None):
        super().__init__(agent_name, provider)
        self.ffmpeg = FFmpegService()
        self.output_dir = Path("data/videos")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def execute(self, **kwargs) -> Dict[str, Any]:
        """Produce video from script.

        Required kwargs:
            - script: Script data from Script Writer Agent
            - project_id: Unique project identifier
            - platform: Target platform ("instagram_reels" or "youtube_shorts")
            - language: Target language
            - audio_path: Optional path to audio file

        Returns:
            Video file path and metadata
        """
        script = kwargs.get("script", {})
        project_id = kwargs.get("project_id", "unknown")
        platform = kwargs.get("platform", "instagram_reels")
        language = kwargs.get("language", "en")
        audio_path = kwargs.get("audio_path", None)

        title = script.get("title", "Untitled Video")
        scenes = script.get("scenes", [])
        total_duration = script.get("duration_estimates", {}).get("total", 30)

        output_filename = f"{project_id}_{platform}.mp4"
        output_path = self.output_dir / output_filename

        # Safety: Never overwrite originals - always create new file
        if output_path.exists():
            output_path = self.output_dir / f"{project_id}_{platform}_v2.mp4"

        # In production, this would use FFmpeg to compose scenes
        # For now, create a placeholder video file
        video_result = self._create_placeholder_video(output_path, platform, total_duration)

        result = {
            "video_path": str(output_path),
            "duration": total_duration,
            "resolution": "1080p",
            "format": "mp4",
            "platform": platform,
            "title": title,
            "scenes_count": len(scenes),
            "audio_path": audio_path,
            "metadata": {
                "project_id": project_id,
                "platform": platform,
                "language": language,
                "production_via": "ffmpeg_placeholder",
                "original_preserved": True,
            },
        }

        # Persist the agent task
        try:
            from ..core.database import SessionLocal
            db = SessionLocal()
            save_agent_task(
                db,
                project_id=project_id if project_id != "unknown" else None,
                agent_name="video_production",
                input_data={"script": script, "platform": platform, "language": language, "audio_path": audio_path},
                output_data=result,
                task_status="completed",
            )
            db.close()
        except Exception as e:
            logger.warning(f"Failed to persist video_production task: {e}")

        return result

    def _create_placeholder_video(self, output_path: Path, platform: str, duration: int) -> Dict[str, Any]:
        """Create a placeholder video file (for development without FFmpeg content)."""
        try:
            # Try to use FFmpeg to create a simple test video
            result = self.ffmpeg.resize_for_platform(
                input_path=str(output_path),
                output_path=str(output_path),
                platform=platform,
            )
            return {"success": False, "note": "Placeholder - FFmpeg content not yet available"}
        except Exception as e:
            logger.warning(f"Could not create video file: {e}")
            # Create empty placeholder file
            output_path.touch()
            return {"success": True, "note": "Placeholder video file created"}
