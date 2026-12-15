"""Infrastructure layer: tiny synchronous event publisher abstraction."""
from __future__ import annotations

from typing import Any, Callable, Dict, List

Subscriber = Callable[[Dict[str, Any]], None]


class EventPublisher:
    """In-memory pub/sub bus used to announce domain events."""

    def __init__(self) -> None:
        """Initialise an empty subscriber registry."""
        self._subscribers: Dict[str, List[Subscriber]] = {}

    def subscribe(self, topic: str, handler: Subscriber) -> None:
        """Register a handler to be invoked for a given topic."""
        self._subscribers.setdefault(topic, []).append(handler)

    def publish(self, topic: str, payload: Dict[str, Any]) -> None:
        """Synchronously deliver a payload to every subscriber of a topic."""
        for handler in self._subscribers.get(topic, []):
            handler(payload)