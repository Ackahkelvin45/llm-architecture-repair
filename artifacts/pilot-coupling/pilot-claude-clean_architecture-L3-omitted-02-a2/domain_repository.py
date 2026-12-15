from abc import ABC, abstractmethod


class OrderRepository(ABC):
    """Port describing persistence operations required for Order aggregates."""

    @abstractmethod
    def save(self, order):
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, order_id):
        raise NotImplementedError

    @abstractmethod
    def list_by_customer(self, customer_id):
        raise NotImplementedError


class CustomerRepository(ABC):
    """Port describing read access to Customer records."""

    @abstractmethod
    def get_by_id(self, customer_id):
        raise NotImplementedError