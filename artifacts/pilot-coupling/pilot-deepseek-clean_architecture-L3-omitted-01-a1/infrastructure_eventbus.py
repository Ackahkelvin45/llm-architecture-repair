"""Infrastructure layer: logging event bus adapter."""
from typing import List

from domain_events import EventBus, OrderPlacedEvent


class LoggingEventBus(EventBus):
    """Event bus that records events in memory and prints a log line."""

    def __init__(self) -> None:
        self._log: List[OrderPlacedEvent] = []

    def publish(self, event: OrderPlacedEvent) -> None:
        """Record and log the published event."""
        self._log.append(event)
        print(f"[event] order placed: {event.order_id} for {event.customer_id}")

    def history(self) -> List[OrderPlacedEvent]:
        """Return every event published so far."""
        return list(self._log)