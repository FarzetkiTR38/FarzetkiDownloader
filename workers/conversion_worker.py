"""
Conversion Worker
=================
QThread-based worker for running FFmpeg conversions in the background.
"""

import logging

from PySide6.QtCore import QThread, Signal

from core.converter.ffmpeg_converter import FFmpegConverter

logger = logging.getLogger("farzetki.workers.conversion")


class ConversionWorker(QThread):
    """
    Background worker for media format conversion.

    Signals:
        progress_updated(float): Conversion progress (0-100).
        conversion_finished(str): Output file path on success.
        conversion_error(str): Error message on failure.
    """

    progress_updated = Signal(float)
    conversion_finished = Signal(str)
    conversion_error = Signal(str)

    def __init__(
        self,
        converter: FFmpegConverter,
        input_path: str,
        output_format: str,
        output_dir: str | None = None,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self._converter = converter
        self._input_path = input_path
        self._output_format = output_format
        self._output_dir = output_dir

    def run(self) -> None:
        """Run FFmpeg conversion in background thread."""
        logger.info("Conversion worker started: %s → %s", self._input_path, self._output_format)

        def progress_callback(percent: float) -> None:
            self.progress_updated.emit(percent)

        try:
            output_path = self._converter.convert(
                input_path=self._input_path,
                output_format=self._output_format,
                output_dir=self._output_dir,
                progress_callback=progress_callback,
            )
            self.conversion_finished.emit(output_path)

        except Exception as e:
            error_msg = str(e)
            logger.error("Conversion failed: %s", error_msg)
            self.conversion_error.emit(error_msg)
