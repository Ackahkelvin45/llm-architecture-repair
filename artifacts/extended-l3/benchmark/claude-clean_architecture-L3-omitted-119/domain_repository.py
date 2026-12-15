from abc import ABC, abstractmethod


class OrderRepository(ABC):
    """Abstract repository port defining persistence operations for Order aggregates."""

    @abstractmethod
    def save(self, order):
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, order_id):
        raise NotImplementedError

    @abstractmethod
    def list_by_customer(self, customer_id):
        raise NotImplementedError