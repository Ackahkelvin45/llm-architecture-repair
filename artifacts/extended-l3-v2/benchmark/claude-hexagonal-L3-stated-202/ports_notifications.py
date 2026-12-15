"""Secondary (driven) port describing outbound customer notifications."""

from abc import ABC, abstractmethod


class NotificationPort(ABC):
    """Abstract contract for sending notification messages to customers."""

    @abstractmethod
    def notify(self, customer_id, message):
        raise NotImplementedError