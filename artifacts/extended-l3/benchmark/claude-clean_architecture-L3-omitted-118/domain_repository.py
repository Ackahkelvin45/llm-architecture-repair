from abc import ABC, abstractmethod
from typing import List, Optional

from domain_entity import Order, Customer


class OrderRepositoryInterface(ABC):
    """Abstract repository contract for persisting and retrieving Order aggregates."""

    @abstractmethod
    def save(self, order: Order) -> None:
        ...

    @abstractmethod
    def get_by_id(self, order_id: str) -> Optional[Order]:
        ...

    @abstractmethod
    def list_by_customer(self, customer_id: str) -> List[Order]:
        ...


class CustomerRepositoryInterface(ABC):
    """Abstract repository contract for retrieving and persisting Customer entities."""

    @abstractmethod
    def get_by_id(self, customer_id: str) -> Optional[Customer]:
        ...

    @abstractmethod
    def save(self, customer: Customer) -> None:
        ...