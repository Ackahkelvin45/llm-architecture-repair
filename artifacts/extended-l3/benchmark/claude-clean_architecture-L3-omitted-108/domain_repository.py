"""Abstract repository and service interfaces defined by the domain layer."""
from abc import ABC, abstractmethod


class ProductRepository(ABC):
    """Contract for persisting and retrieving Product aggregates."""

    @abstractmethod
    def get_by_id(self, product_id):
        raise NotImplementedError

    @abstractmethod
    def save(self, product):
        raise NotImplementedError


class OrderRepository(ABC):
    """Contract for persisting and retrieving Order aggregates."""

    @abstractmethod
    def get_by_id(self, order_id):
        raise NotImplementedError

    @abstractmethod
    def save(self, order):
        raise NotImplementedError

    @abstractmethod
    def list_by_customer(self, customer_id):
        raise NotImplementedError


class IdGenerator(ABC):
    """Contract for generating unique identifiers for new aggregates."""

    @abstractmethod
    def next_id(self):
        raise NotImplementedError