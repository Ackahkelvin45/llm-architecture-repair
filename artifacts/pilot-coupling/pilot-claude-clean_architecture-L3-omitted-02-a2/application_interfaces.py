from abc import ABC, abstractmethod


class IdGenerator(ABC):
    """Port for generating unique identifiers for newly created entities."""

    @abstractmethod
    def next_id(self):
        raise NotImplementedError


class NotificationGateway(ABC):
    """Port for sending notifications about order lifecycle events."""

    @abstractmethod
    def notify_order_placed(self, order, customer):
        raise NotImplementedError

    @abstractmethod
    def notify_order_cancelled(self, order, customer):
        raise NotImplementedError