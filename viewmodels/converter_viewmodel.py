"""
Converter ViewModel
===================
Manages format conversion operations with
FFmpeg, running in background threads.
"""

import logging

from PySide6.QtCore import QObject, Signal

from core.converter.ffmpeg_converter import FFmpegConverter
from workers.conversion_worker import ConversionWorker

logger = logging.getLogger("farzetki.viewmodels.converter")


class ConverterViewModel(QObject):
    """
    ViewModel for the converter page.

    Signals:
        progress_updated(float, str): (percent, info_text)
        conversion_finished(str): output file path
        conversion_error(str): error message
    """

    progress_updated = Signal(float, str)
    conversion_finished = Signal(str)
    conversion_error = Signal(str)

    def __init__(self, ffmpeg_path: str = "", parent=None) -> None:
        super().__init__(parent)
        self._converter = FFmpegConverter(ffmpeg_path)
        self._worker: ConversionWorker | None = None

    def start_conversion(self, input_file: str, output_format: str) -> None:
        """
        Start a format conversion in the background.

        Args:
            input_file: Path to the input media file.
            output_format: Target format (e.g., "mp4", "mp3").
        """
        if not self._converter.is_available():
            self.conversion_error.emit(
                "FFmpeg bulunamadı. Lütfen FFmpeg'i yükleyin veya Ayarlar'dan yolunu belirtin."
            )
            return

        if not self._converter.can_convert(input_file, output_format):
            self.conversion_error.emit(
                f"Bu dönüştürme desteklenmiyor: {input_file} → .{output_format}"
            )
            return

        self._worker = ConversionWorker(
            converter=self._converter,
            input_path=input_file,
            output_format=output_format,
        )
        self._worker.progress_updated.connect(self._on_progress)
        self._worker.conversion_finished.connect(self._on_finished)
        self._worker.conversion_error.connect(self._on_error)
        self._worker.start()

    def _on_progress(self, percent: float) -> None:
        """Handle progress updates."""
        self.progress_updated.emit(percent, f"Dönüştürülüyor... {percent:.0f}%")

    def _on_finished(self, output_path: str) -> None:
        """Handle conversion success."""
        logger.info("Conversion complete: %s", output_path)
        self.conversion_finished.emit(output_path)

    def _on_error(self, error: str) -> None:
        """Handle conversion failure."""
        logger.error("Conversion error: %s", error)
        self.conversion_error.emit(error)

    def set_ffmpeg_path(self, path: str) -> None:
        """Update the FFmpeg path for the converter."""
        self._converter.set_ffmpeg_path(path)
