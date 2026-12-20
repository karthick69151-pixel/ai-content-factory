"""FFmpeg service for video processing and composition."""

import subprocess
import os
import logging
from pathlib import Path
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)


class FFmpegService:
    """Service class for FFmpeg-based video operations."""

    def __init__(self, ffmpeg_path: str = "ffmpeg"):
        self.ffmpeg_path = ffmpeg_path
        self._verify_ffmpeg_available()

    def _verify_ffmpeg_available(self):
        """Verify FFmpeg is available on the system."""
        try:
            result = subprocess.run(
                [self.ffmpeg_path, "-version"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            if result.returncode != 0:
                logger.warning("FFmpeg not available - video processing will be limited")
            else:
                logger.info("FFmpeg service initialized successfully")
        except FileNotFoundError:
            logger.warning("FFmpeg not found - video processing will be limited")
        except Exception as e:
            logger.error(f"FFmpeg verification error: {e}")

    def get_ffmpeg_version(self) -> Optional[str]:
        """Get FFmpeg version string."""
        try:
            result = subprocess.run(
                [self.ffmpeg_path, "-version"],
                capture_output=True,
                text=True,
                timeout=5,
            )
            return result.stderr.split("\n")[0] if result.stderr else None
        except Exception:
            return None

    def convert_format(
        self,
        input_path: str,
        output_path: str,
        target_format: str = "mp4",
        **kwargs,
    ) -> Dict[str, Any]:
        """Convert video to target format.

        CRITICAL: Never overwrites original videos.
        """
        if not os.path.exists(input_path):
            return {"success": False, "error": f"Input file not found: {input_path}"}

        if os.path.abspath(input_path) == os.path.abspath(output_path):
            return {"success": False, "error": "Output path must differ from input path - never overwrite originals"}

        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)

        cmd = [self.ffmpeg_path, "-i", input_path]

        if target_format.lower() == "mp4":
            cmd.extend(["-codec", "libx264", "-preset", "medium", "-crf", "23"])
        elif target_format.lower() == "mov":
            cmd.extend(["-codec", "prores"])
        else:
            cmd.extend(["-codec", "libx264"])

        for key, value in kwargs.items():
            if value is not None:
                cmd.extend([f"-{key}", str(value)])

        cmd.append(output_path)

        logger.info(f"Converting {input_path} to {output_path}")

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
            )

            if result.returncode == 0:
                if os.path.exists(output_path):
                    file_size = os.path.getsize(output_path)
                    return {
                        "success": True,
                        "output_path": output_path,
                        "file_size": file_size,
                    }
                else:
                    return {"success": False, "error": "FFmpeg ran but output file not created"}
            else:
                return {
                    "success": False,
                    "error": f"FFmpeg error: {result.stderr[:200] if result.stderr else 'unknown error'}",
                }

        except subprocess.TimeoutExpired:
            return {"success": False, "error": "FFmpeg process timed out"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def resize_for_platform(
        self,
        input_path: str,
        output_path: str,
        platform: str = "instagram",
    ) -> Dict[str, Any]:
        """Resize video for specific platform specifications."""
        platform_specs = {
            "instagram_reels": {"width": 1080, "height": 1920, "aspect": "9:16"},
            "youtube_shorts": {"width": 1080, "height": 1920, "aspect": "9:16"},
            "instagram_feed": {"width": 1080, "height": 1080, "aspect": "1:1"},
        }

        spec = platform_specs.get(platform, platform_specs["instagram_reels"])

        try:
            cmd = [
                self.ffmpeg_path,
                "-i", input_path,
                "-vf", f"scale={spec['width']}:{spec['height']}",
                "-codec", "libx264",
                "-preset", "medium",
                "-crf", "23",
                output_path,
            ]

            logger.info(f"Resizing for {platform}: {input_path} -> {output_path}")

            result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)

            if result.returncode == 0 and os.path.exists(output_path):
                return {
                    "success": True,
                    "output_path": output_path,
                    "spec": spec,
                }
            else:
                return {
                    "success": False,
                    "error": result.stderr[:200] if result.stderr else "Unknown error",
                }

        except Exception as e:
            return {"success": False, "error": str(e)}