"""Domain layer: event definitions and the event bus port."""
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class OrderPlacedEvent:
    """Emitted once an order has been successfully placed."""

    order_id: str
    customer_id: str


class EventBus(ABC):
    """Abstract port for publishing domain events."""

    @abstractmethod
    def publish(self, event: OrderPlacedEvent) -> None:
        """Publish a domain event to interested subscribers."""