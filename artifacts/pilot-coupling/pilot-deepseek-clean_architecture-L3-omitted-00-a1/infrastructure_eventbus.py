"""Infrastructure layer: in-process event bus adapter.

Implements the ``EventPublisherPort`` by recording published events and
dispatching them to registered handlers. This is where cross-cutting
concerns such as logging or messaging integration would live.
"""

from __future__ import annotations

from typing import Any, Callable, Dict, List

from application_port import EventPublisherPort


class InMemoryEventBus(EventPublisherPort):
    """Simple synchronous event bus implementing the publisher port.

    Handlers are registered per event type. Published events are stored so
    tests and downstream adapters can inspect what was emitted.
    """

    def __init__(self) -> None:
        """Initialise an empty handler registry and event log."""
        self._handlers: Dict[str, List[Callable[[Dict[str, Any]], None]]] = {}
        self._published: List[Dict[str, Any]] = []

    def subscribe(self, event_type: str, handler: Callable[[Dict[str, Any]], None]) -> None:
        """Register a handler for a given event type.

        Args:
            event_type: The ``type`` field the handler responds to.
            handler: Callable invoked with the event payload.
        """
        self._handlers.setdefault(event_type, []).append(handler)

    def publish_all(self, events: List[Dict[str, Any]]) -> None:
        """Record and dispatch each event in the list."""
        for event in events:
            self._published.append(event)
            for handler in self._handlers.get(event.get("type", ""), []):
                handler(event)

    def published_events(self) -> List[Dict[str, Any]]:
        """Return a copy of the event log."""
        return list(self._published)