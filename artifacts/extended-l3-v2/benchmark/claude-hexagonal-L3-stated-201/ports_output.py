from abc import ABC, abstractmethod


class NotificationPort(ABC):
    """Driven port describing outbound notification behaviour.

    Implemented by non-stateful adapters that deliver messages to
    external systems such as consoles, email gateways, or message buses.
    """

    @abstractmethod
    def notify(self, order_id, message):
        raise NotImplementedError