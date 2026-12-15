from abc import ABC, abstractmethod


class ProductRepositoryPort(ABC):
    """Abstract port describing persistence operations required for products."""

    @abstractmethod
    def get_by_id(self, product_id):
        raise NotImplementedError

    @abstractmethod
    def save(self, product):
        raise NotImplementedError


class OrderRepositoryPort(ABC):
    """Abstract port describing persistence operations required for orders."""

    @abstractmethod
    def next_id(self):
        raise NotImplementedError

    @abstractmethod
    def save(self, order):
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, order_id):
        raise NotImplementedError


class NotificationPort(ABC):
    """Abstract port describing outbound customer notification behaviour."""

    @abstractmethod
    def notify_order_placed(self, customer_id, order_id, total_amount):
        raise NotImplementedError