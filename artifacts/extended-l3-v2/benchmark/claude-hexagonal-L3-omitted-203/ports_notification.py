from abc import ABC, abstractmethod


class NotificationPort(ABC):
    """Port describing the outbound notification capability required by the core."""

    @abstractmethod
    def send_confirmation(self, customer_id, order):
        raise NotImplementedError