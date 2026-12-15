from abc import ABC, abstractmethod


class OrderRepository(ABC):
    """Defines the persistence contract for Order aggregates."""

    @abstractmethod
    def save(self, order):
        ...

    @abstractmethod
    def get_by_id(self, order_id):
        ...

    @abstractmethod
    def list_by_customer(self, customer_id):
        ...


class CustomerRepository(ABC):
    """Defines the persistence contract for Customer entities."""

    @abstractmethod
    def get_by_id(self, customer_id):
        ...

    @abstractmethod
    def save(self, customer):
        ...