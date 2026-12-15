"""Port module defining the abstract contract for notification adapters."""

from abc import ABC, abstractmethod


class NotificationService(ABC):
    """
    Port describing the operations a notification adapter must expose.
    """

    @abstractmethod
    def notify_order_placed(self, order_id: str, customer_id: str) -> None:
        raise NotImplementedError