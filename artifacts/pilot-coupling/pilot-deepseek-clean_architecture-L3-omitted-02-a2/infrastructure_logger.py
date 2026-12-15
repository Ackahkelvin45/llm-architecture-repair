"""Infrastructure logging helper used by outer layers."""

import datetime
import sys


class ConsoleLogger:
    """Writes timestamped log lines to a stream."""

    def __init__(self, stream=None):
        self._stream = stream or sys.stdout

    def _write(self, level: str, message: str) -> None:
        stamp = datetime.datetime.utcnow().isoformat(timespec="seconds")
        self._stream.write(f"[{stamp}] {level}: {message}\n")

    def info(self, message: str) -> None:
        """Log an informational message."""
        self._write("INFO", message)

    def error(self, message: str) -> None:
        """Log an error message."""
        self._write("ERROR", message)