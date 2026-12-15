from abc import ABC, abstractmethod
from typing import List, Optional

from domain_entities import Order


class OrderRepository(ABC):
    """Port describing the persistence operations required for Order aggregates."""

    @abstractmethod
    def save(self, order: Order) -> None:
        ...

    @abstractmethod
    def get_by_id(self, order_id: str) -> Optional[Order]:
        ...

    @abstractmethod
    def list_by_customer(self, customer_id: str) -> List[Order]:
        ...


class ProductRepository(ABC):
    """Port describing stock and pricing lookups required to place orders."""

    @abstractmethod
    def get_stock(self, product_id: str) -> int:
        ...

    @abstractmethod
    def reserve_stock(self, product_id: str, quantity: int) -> None:
        ...

    @abstractmethod
    def get_price(self, product_id: str):
        ...