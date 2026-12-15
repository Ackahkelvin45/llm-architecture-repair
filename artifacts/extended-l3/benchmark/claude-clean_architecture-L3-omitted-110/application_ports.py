from abc import ABC, abstractmethod


class IdGenerator(ABC):
    """Port for generating unique identifiers for newly created aggregates."""

    @abstractmethod
    def new_id(self) -> str:
        ...


class NotificationService(ABC):
    """Port for dispatching notifications about order lifecycle events."""

    @abstractmethod
    def notify_order_placed(self, order) -> None:
        ...

    @abstractmethod
    def notify_order_cancelled(self, order) -> None:
        ...