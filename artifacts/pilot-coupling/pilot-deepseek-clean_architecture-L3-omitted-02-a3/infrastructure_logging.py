"""Infrastructure layer: lightweight logging adapter for domain events."""
from __future__ import annotations

from typing import Any, Dict, List


class EventLog:
    """Collects published event payloads so they can be inspected later."""

    def __init__(self) -> None:
        """Initialise an empty list of recorded events."""
        self._events: List[Dict[str, Any]] = []

    def record(self, payload: Dict[str, Any]) -> None:
        """Append an event payload to the in-memory log."""
        self._events.append(payload)

    def entries(self) -> List[Dict[str, Any]]:
        """Return a copy of all recorded event payloads."""
        return list(self._events)