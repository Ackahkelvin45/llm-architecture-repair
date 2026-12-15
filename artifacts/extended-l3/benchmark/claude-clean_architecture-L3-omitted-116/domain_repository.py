from abc import ABC, abstractmethod


class OrderRepository(ABC):
    """Port defining persistence operations for Order aggregates."""

    @abstractmethod
    def save(self, order):
        ...

    @abstractmethod
    def get(self, order_id):
        ...

    @abstractmethod
    def next_id(self):
        ...


class ProductRepository(ABC):
    """Port defining persistence operations for Product entities."""

    @abstractmethod
    def get(self, product_id):
        ...

    @abstractmethod
    def save(self, product):
        ...


class CustomerRepository(ABC):
    """Port defining persistence operations for Customer entities."""

    @abstractmethod
    def get(self, customer_id):
        ...