"""
FFmpeg Converter
================
Wrapper for FFmpeg format conversion with progress reporting.
"""

import logging
import os
import re
import shutil
import subprocess
from pathlib import Path
from typing import Callable

logger = logging.getLogger("farzetki.core.converter")


class FFmpegConverter:
    """
    FFmpeg-based media format converter.

    Supported conversions:
        MKV  → MP4
        WEBM → MP4
        MP4  → MP3
        MP4  → WAV

    Features:
        - Progress callback with estimated percent
        - Error handling with descriptive messages
        - Configurable FFmpeg path
    """

    # Valid conversion pairs: {input_ext: [output_exts]}
    VALID_CONVERSIONS: dict[str, list[str]] = {
        ".mkv": [".mp4"],
        ".webm": [".mp4"],
        ".mp4": [".mp3", ".wav"],
        ".avi": [".mp4"],
        ".mov": [".mp4"],
    }

    def __init__(self, ffmpeg_path: str = "") -> None:
        """
        Initialize the converter.

        Args:
            ffmpeg_path: Path to ffmpeg binary. If empty, uses system PATH.
        """
        self._ffmpeg_path = ffmpeg_path or "ffmpeg"

    def set_ffmpeg_path(self, path: str) -> None:
        """Update the FFmpeg binary path."""
        self._ffmpeg_path = path or "ffmpeg"

    def is_available(self) -> bool:
        """Check if FFmpeg is available."""
        if self._ffmpeg_path != "ffmpeg" and os.path.isfile(self._ffmpeg_path):
            return True
        return shutil.which("ffmpeg") is not None

    def can_convert(self, input_path: str, output_format: str) -> bool:
        """
        Check if a conversion is supported.

        Args:
            input_path: Path to input file.
            output_format: Target format extension (e.g., "mp4", ".mp4").

        Returns:
            True if the conversion is supported.
        """
        input_ext = Path(input_path).suffix.lower()
        out_ext = output_format if output_format.startswith(".") else f".{output_format}"
        valid_outputs = self.VALID_CONVERSIONS.get(input_ext, [])
        return out_ext.lower() in valid_outputs

    def convert(
        self,
        input_path: str,
        output_format: str,
        output_dir: str | None = None,
        progress_callback: Callable[[float], None] | None = None,
    ) -> str:
        """
        Convert a media file to a different format.

        Args:
            input_path: Path to the input file.
            output_format: Target format (e.g., "mp4", "mp3").
            output_dir: Output directory. If None, uses input file's directory.
            progress_callback: Optional callback(percent: float).

        Returns:
            Path to the output file.

        Raises:
            FileNotFoundError: If input file doesn't exist.
            ValueError: If conversion is not supported.
            RuntimeError: If FFmpeg fails.
        """
        if not os.path.isfile(input_path):
            raise FileNotFoundError(f"Input file not found: {input_path}")

        if not self.is_available():
            raise RuntimeError("FFmpeg is not available")

        out_ext = output_format if output_format.startswith(".") else f".{output_format}"
        input_path_obj = Path(input_path)

        if not self.can_convert(input_path, output_format):
            raise ValueError(
                f"Unsupported conversion: {input_path_obj.suffix} → {out_ext}"
            )

        # Determine output path
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            output_path = str(Path(output_dir) / (input_path_obj.stem + out_ext))
        else:
            output_path = str(input_path_obj.with_suffix(out_ext))

        # Get input duration for progress calculation
        duration = self._get_duration(input_path)

        # Build FFmpeg command
        cmd = [self._ffmpeg_path, "-i", input_path, "-y"]

        if out_ext in (".mp3", ".wav"):
            # Audio extraction
            cmd.extend(["-vn"])  # No video
            if out_ext == ".mp3":
                cmd.extend(["-acodec", "libmp3lame", "-ab", "192k"])
            elif out_ext == ".wav":
                cmd.extend(["-acodec", "pcm_s16le"])
        else:
            # Video conversion
            cmd.extend(["-c:v", "copy", "-c:a", "copy"])

        cmd.append(output_path)

        logger.info("Converting: %s → %s", input_path, output_path)

        # Run FFmpeg with progress parsing
        try:
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                universal_newlines=True,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )

            # FFmpeg outputs progress to stderr
            stderr_output = ""
            if process.stderr:
                for line in process.stderr:
                    stderr_output += line
                    if duration > 0 and progress_callback:
                        time_match = re.search(r"time=(\d{2}):(\d{2}):(\d{2})\.(\d{2})", line)
                        if time_match:
                            h, m, s, _ = map(int, time_match.groups())
                            current = h * 3600 + m * 60 + s
                            percent = min(current / duration * 100, 100)
                            progress_callback(percent)

            process.wait()

            if process.returncode != 0:
                raise RuntimeError(f"FFmpeg failed (exit code {process.returncode}): {stderr_output[-200:]}")

            if progress_callback:
                progress_callback(100.0)

            logger.info("Conversion complete: %s", output_path)
            return output_path

        except Exception as e:
            logger.error("Conversion failed: %s", e)
            # Clean up partial output
            if os.path.exists(output_path):
                try:
                    os.remove(output_path)
                except OSError:
                    pass
            raise

    def _get_duration(self, file_path: str) -> float:
        """
        Get media file duration in seconds using FFmpeg.

        Args:
            file_path: Path to the media file.

        Returns:
            Duration in seconds, or 0 if unknown.
        """
        try:
            cmd = [
                self._ffmpeg_path, "-i", file_path,
                "-hide_banner", "-f", "null", "-"
            ]
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=30,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
            )
            # Parse duration from stderr
            match = re.search(r"Duration: (\d{2}):(\d{2}):(\d{2})\.(\d{2})", result.stderr)
            if match:
                h, m, s, _ = map(int, match.groups())
                return h * 3600 + m * 60 + s
        except (subprocess.TimeoutExpired, OSError):
            pass
        return 0
