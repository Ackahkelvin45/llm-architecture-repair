from abc import ABC, abstractmethod


class OrderRepositoryPort(ABC):
    """Abstract port describing persistence operations required for orders."""

    @abstractmethod
    def save(self, order):
        ...

    @abstractmethod
    def get_by_id(self, order_id):
        ...

    @abstractmethod
    def list_all(self):
        ...


class InventoryPort(ABC):
    """Abstract port describing inventory checking and reservation operations."""

    @abstractmethod
    def check_stock(self, product_id, quantity):
        ...

    @abstractmethod
    def reserve_stock(self, product_id, quantity):
        ...


class NotificationPort(ABC):
    """Abstract port describing outgoing notification operations."""

    @abstractmethod
    def notify_order_placed(self, order):
        ...


class IdGeneratorPort(ABC):
    """Abstract port describing unique identifier generation."""

    @abstractmethod
    def next_id(self):
        ...