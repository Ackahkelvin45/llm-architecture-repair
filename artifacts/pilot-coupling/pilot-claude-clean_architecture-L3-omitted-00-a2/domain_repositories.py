from abc import ABC, abstractmethod
from typing import Optional, List
from domain_entities import Order, Customer


class OrderRepository(ABC):
    """Abstract repository defining persistence operations for Order aggregates."""

    @abstractmethod
    def save(self, order: Order) -> None:
        ...

    @abstractmethod
    def get_by_id(self, order_id: str) -> Optional[Order]:
        ...

    @abstractmethod
    def list_by_customer(self, customer_id: str) -> List[Order]:
        ...


class CustomerRepository(ABC):
    """Abstract repository defining persistence operations for Customer entities."""

    @abstractmethod
    def get_by_id(self, customer_id: str) -> Optional[Customer]:
        ...

    @abstractmethod
    def save(self, customer: Customer) -> None:
        ...