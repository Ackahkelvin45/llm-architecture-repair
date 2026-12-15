"""Infrastructure layer: in-process event bus."""

from typing import Callable, Dict, List, Type

from domain_event import DomainEvent


class InMemoryEventBus:
    """A minimal in-process publish/subscribe event bus."""

    def __init__(self) -> None:
        self._handlers: Dict[Type[DomainEvent], List[Callable[[DomainEvent], None]]] = {}

    def subscribe(
        self, event_type: Type[DomainEvent], handler: Callable[[DomainEvent], None]
    ) -> None:
        """Register a handler for the given event type."""
        self._handlers.setdefault(event_type, []).append(handler)

    def publish(self, event: DomainEvent) -> None:
        """Dispatch the event to all handlers registered for its type."""
        for handler in self._handlers.get(type(event), []):
            handler(event)