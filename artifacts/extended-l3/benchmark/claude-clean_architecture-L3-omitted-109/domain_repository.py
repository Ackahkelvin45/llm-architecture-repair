from abc import ABC, abstractmethod


class OrderRepositoryInterface(ABC):
    """Abstract contract describing order persistence operations."""

    @abstractmethod
    def save(self, order):
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, order_id):
        raise NotImplementedError


class ProductRepositoryInterface(ABC):
    """Abstract contract describing product persistence operations."""

    @abstractmethod
    def get_by_id(self, product_id):
        raise NotImplementedError

    @abstractmethod
    def save(self, product):
        raise NotImplementedError