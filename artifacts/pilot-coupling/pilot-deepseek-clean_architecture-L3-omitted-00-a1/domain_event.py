"""Domain layer: event definitions for the ordering domain.

Events are plain data carriers emitted by aggregates. Defining the canonical
event names here prevents stringly-typed drift between the domain and the
infrastructure event publisher.
"""

from __future__ import annotations

from typing import Any, Dict


class DomainEvent:
    """Base representation of a domain event.

    Subclasses narrow the payload contract while sharing the common
    ``event_type`` accessor used by infrastructure adapters.
    """

    event_type: str = "DomainEvent"

    def __init__(self, payload: Dict[str, Any]) -> None:
        """Store the event payload.

        Args:
            payload: The data carried by the event.
        """
        self.payload = payload

    def as_dict(self) -> Dict[str, Any]:
        """Return the event as a serialisable mapping."""
        return {"type": self.event_type, **self.payload}


class OrderConfirmedEvent(DomainEvent):
    """Event emitted when an order transitions to the confirmed state."""

    event_type = "OrderConfirmed"