from abc import ABC, abstractmethod


class IdGenerator(ABC):
    """Port for generating unique identifiers for new aggregates."""

    @abstractmethod
    def next_id(self) -> str:
        ...


class NotificationGateway(ABC):
    """Port for sending notifications about order events."""

    @abstractmethod
    def notify_order_placed(self, order):
        ...

    @abstractmethod
    def notify_order_cancelled(self, order):
        ...