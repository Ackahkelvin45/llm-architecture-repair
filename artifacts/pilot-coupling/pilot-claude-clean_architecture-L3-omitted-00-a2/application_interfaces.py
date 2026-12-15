from abc import ABC, abstractmethod


class IdGenerator(ABC):
    """Port defining the contract for generating unique identifiers."""

    @abstractmethod
    def next_id(self, prefix: str = "") -> str:
        ...


class NotificationPort(ABC):
    """Port defining the contract for sending notifications to customers."""

    @abstractmethod
    def notify_order_placed(self, customer_email: str, order_id: str, total: float) -> None:
        ...