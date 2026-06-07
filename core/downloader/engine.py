"""
Download Engine
===============
yt-dlp wrapper providing download, metadata extraction,
and playlist handling with progress callbacks.
"""

import logging
import os
import shutil
from pathlib import Path
from typing import Any, Callable

import yt_dlp

from core.downloader.models import (
    DownloadItem,
    DownloadResult,
    DownloadStatus,
    MediaFormat,
    QualityPreset,
    VideoMetadata,
)
from core.downloader.providers import detect_provider

logger = logging.getLogger("farzetki.core.engine")


# Quality preset → yt-dlp format string
_QUALITY_FORMAT_MAP: dict[QualityPreset, str] = {
    QualityPreset.BEST: "bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
    QualityPreset.P1080: "bestvideo[height<=1080][ext=mp4]+bestaudio[ext=m4a]/best[height<=1080][ext=mp4]/best",
    QualityPreset.P720: "bestvideo[height<=720][ext=mp4]+bestaudio[ext=m4a]/best[height<=720][ext=mp4]/best",
    QualityPreset.P480: "bestvideo[height<=480][ext=mp4]+bestaudio[ext=m4a]/best[height<=480][ext=mp4]/best",
    QualityPreset.P360: "bestvideo[height<=360][ext=mp4]+bestaudio[ext=m4a]/best[height<=360][ext=mp4]/best",
}

_AUDIO_FORMAT: str = "bestaudio/best"


class DownloadEngine:
    """
    Core download engine wrapping yt-dlp.

    Provides:
        - Single video download
        - Metadata extraction
        - Playlist info retrieval
        - Progress callback support
        - Configurable FFmpeg path
    """

    def __init__(self, ffmpeg_path: str = "") -> None:
        """
        Initialize the download engine.

        Args:
            ffmpeg_path: Path to ffmpeg binary. If empty, uses system PATH.
        """
        self._ffmpeg_path = ffmpeg_path
        self._has_ffmpeg = self._check_ffmpeg()

    def _check_ffmpeg(self) -> bool:
        """Check if FFmpeg is available."""
        if self._ffmpeg_path and os.path.isfile(self._ffmpeg_path):
            return True
        return shutil.which("ffmpeg") is not None

    def set_ffmpeg_path(self, path: str) -> None:
        """Update the FFmpeg path."""
        self._ffmpeg_path = path
        self._has_ffmpeg = self._check_ffmpeg()

    def _get_base_opts(self) -> dict[str, Any]:
        """Return base yt-dlp options common to all operations."""
        opts: dict[str, Any] = {
            "quiet": True,
            "no_warnings": True,
            "restrictfilenames": False,
            "windowsfilenames": True,
            "nooverwrites": True,
            "ignoreerrors": False,
        }
        if self._ffmpeg_path:
            opts["ffmpeg_location"] = os.path.dirname(self._ffmpeg_path)
        return opts

    def extract_metadata(self, url: str) -> VideoMetadata:
        """
        Extract video metadata without downloading.

        Args:
            url: Video URL.

        Returns:
            VideoMetadata with title, duration, thumbnail, estimated size.

        Raises:
            Exception: If metadata extraction fails.
        """
        logger.info("Extracting metadata for: %s", url)
        opts = self._get_base_opts()
        opts["skip_download"] = True

        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)

        if info is None:
            raise ValueError(f"Could not extract info for URL: {url}")

        provider = detect_provider(url)

        # Estimate file size from best format
        estimated_size = info.get("filesize") or info.get("filesize_approx") or 0
        if not estimated_size and info.get("formats"):
            # Sum best video + audio format sizes
            for fmt in reversed(info["formats"]):
                size = fmt.get("filesize") or fmt.get("filesize_approx") or 0
                if size > estimated_size:
                    estimated_size = size

        metadata = VideoMetadata(
            title=info.get("title", "Bilinmeyen Video"),
            duration=info.get("duration", 0) or 0,
            thumbnail_url=info.get("thumbnail", ""),
            estimated_size=estimated_size,
            provider=provider,
            uploader=info.get("uploader", ""),
            description=info.get("description", ""),
        )

        logger.info("Metadata extracted: %s (%s)", metadata.title, metadata.duration_str)
        return metadata

    def download(
        self,
        item: DownloadItem,
        progress_callback: Callable[[float, str, str], None] | None = None,
        cancelled_check: Callable[[], bool] | None = None,
    ) -> DownloadResult:
        """
        Download a single video/audio.

        Args:
            item: DownloadItem with URL, format, quality, destination.
            progress_callback: Optional callback(percent, speed, eta).
            cancelled_check: Optional callable returning True if cancelled.

        Returns:
            DownloadResult with success status and file path.
        """
        logger.info("Starting download: %s [%s, %s]", item.url, item.format.value, item.quality.value)

        # Build output path
        dest_dir = item.destination or "downloads"
        os.makedirs(dest_dir, exist_ok=True)
        outtmpl = os.path.join(dest_dir, "%(title)s.%(ext)s")

        # Build yt-dlp options
        opts = self._get_base_opts()
        opts["outtmpl"] = outtmpl

        if item.format == MediaFormat.MP3:
            opts["format"] = _AUDIO_FORMAT
            opts["postprocessors"] = [{
                "key": "FFmpegExtractAudio",
                "preferredcodec": "mp3",
                "preferredquality": "192",
            }]
        else:
            fmt_str = _QUALITY_FORMAT_MAP.get(item.quality, _QUALITY_FORMAT_MAP[QualityPreset.BEST])
            if not self._has_ffmpeg:
                fmt_str = "best[ext=mp4]/best"
            opts["format"] = fmt_str
            opts["merge_output_format"] = "mp4"
            if self._has_ffmpeg:
                opts["postprocessors"] = [{
                    "key": "FFmpegVideoConvertor",
                    "preferedformat": "mp4",
                }]

        # Progress hook
        def _progress_hook(d: dict) -> None:
            if cancelled_check and cancelled_check():
                raise Exception("Download cancelled by user")

            if d["status"] == "downloading" and progress_callback:
                percent_str = d.get("_percent_str", "0%").strip().rstrip("%")
                try:
                    percent = float(percent_str)
                except ValueError:
                    percent = 0.0
                speed = d.get("_speed_str", "").strip()
                eta = d.get("_eta_str", "").strip()
                progress_callback(percent, speed, eta)

            elif d["status"] == "finished" and progress_callback:
                progress_callback(100.0, "", "")

        opts["progress_hooks"] = [_progress_hook]

        try:
            with yt_dlp.YoutubeDL(opts) as ydl:
                info = ydl.extract_info(item.url, download=True)

            if info is None:
                return DownloadResult(
                    success=False,
                    item=item,
                    error="Download returned no info",
                )

            # Determine output file path
            file_path = ""
            if info:
                prepared = yt_dlp.YoutubeDL(opts).prepare_filename(info)
                if item.format == MediaFormat.MP3:
                    file_path = str(Path(prepared).with_suffix(".mp3"))
                else:
                    file_path = str(Path(prepared).with_suffix(".mp4"))

            file_size = 0
            if file_path and os.path.exists(file_path):
                file_size = os.path.getsize(file_path)

            item.title = info.get("title", item.title)
            item.file_path = file_path
            item.file_size = file_size

            logger.info("Download completed: %s -> %s", item.title, file_path)

            return DownloadResult(
                success=True,
                item=item,
                file_path=file_path,
                file_size=file_size,
            )

        except Exception as e:
            error_msg = str(e)
            logger.error("Download failed for %s: %s", item.url, error_msg)
            return DownloadResult(
                success=False,
                item=item,
                error=error_msg,
            )

    def get_playlist_info(self, url: str) -> dict[str, Any]:
        """
        Extract playlist metadata without downloading.

        Args:
            url: Playlist URL.

        Returns:
            Dict with 'title', 'video_count', 'entries' keys.
        """
        logger.info("Fetching playlist info: %s", url)
        opts = self._get_base_opts()
        opts["extract_flat"] = True
        opts["skip_download"] = True

        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)

        if info is None:
            raise ValueError(f"Could not extract playlist info: {url}")

        entries = info.get("entries", []) or []

        result = {
            "title": info.get("title", "Bilinmeyen Playlist"),
            "video_count": len(entries),
            "entries": [
                {
                    "url": e.get("url", ""),
                    "title": e.get("title", ""),
                    "duration": e.get("duration", 0),
                }
                for e in entries
                if e
            ],
        }

        logger.info("Playlist info: %s (%d videos)", result["title"], result["video_count"])
        return result
