"""Infrastructure layer: logging subscriber for domain events.

A concrete side-effect adapter that reacts to published events. Keeping it
here demonstrates how new reactions can be added without touching the
application or domain rings.
"""

from __future__ import annotations

from typing import Any, Dict, List


class EventLogWriter:
    """Collects human-readable lines describing published domain events.

    Useful for audit trails in demonstrations and tests without pulling in an
    external logging framework.
    """

    def __init__(self) -> None:
        """Initialise an empty log buffer."""
        self._lines: List[str] = []

    def __call__(self, event: Dict[str, Any]) -> None:
        """Handle an event by appending a formatted log line."""
        self._lines.append(
            f"[event] {event.get('type')} order={event.get('order_id')} "
            f"total={event.get('total')}"
        )

    def lines(self) -> List[str]:
        """Return the accumulated log lines."""
        return list(self._lines)