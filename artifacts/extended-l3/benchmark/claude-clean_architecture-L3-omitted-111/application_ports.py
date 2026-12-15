from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import Order, Product
from domain_value_objects import Money


class OrderRepositoryPort(ABC):
    """Abstract port defining persistence operations for Order aggregates."""

    @abstractmethod
    def save(self, order: Order) -> None:
        ...

    @abstractmethod
    def get_by_id(self, order_id: str) -> Optional[Order]:
        ...


class ProductRepositoryPort(ABC):
    """Abstract port defining lookup operations for Product entities."""

    @abstractmethod
    def get_by_id(self, product_id: str) -> Optional[Product]:
        ...


class PaymentGatewayPort(ABC):
    """Abstract port defining the contract for charging payments."""

    @abstractmethod
    def charge(self, customer_id: str, amount: Money) -> bool:
        ...


class NotificationPort(ABC):
    """Abstract port defining the contract for sending order notifications."""

    @abstractmethod
    def notify_order_confirmed(self, order: Order) -> None:
        ...