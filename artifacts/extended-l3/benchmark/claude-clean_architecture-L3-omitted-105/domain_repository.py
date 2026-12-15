from abc import ABC, abstractmethod


class OrderRepository(ABC):
    """Abstract persistence contract for Order aggregates."""

    @abstractmethod
    def save(self, order):
        ...

    @abstractmethod
    def get(self, order_id):
        ...

    @abstractmethod
    def list_by_customer(self, customer_id):
        ...


class ProductRepository(ABC):
    """Abstract persistence contract for Product entities."""

    @abstractmethod
    def get(self, product_id):
        ...

    @abstractmethod
    def save(self, product):
        ...