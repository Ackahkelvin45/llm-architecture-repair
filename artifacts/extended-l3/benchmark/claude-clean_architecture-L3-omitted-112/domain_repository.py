"""Repository interfaces (ports) that the domain expects the outer layers to fulfil."""
from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import Order, Customer


class OrderRepository(ABC):
    """Abstract persistence contract for Order aggregates."""

    @abstractmethod
    def save(self, order: Order) -> None:
        raise NotImplementedError

    @abstractmethod
    def get_by_id(self, order_id: str) -> Optional[Order]:
        raise NotImplementedError

    @abstractmethod
    def delete(self, order_id: str) -> None:
        raise NotImplementedError


class CustomerRepository(ABC):
    """Abstract persistence contract for Customer entities."""

    @abstractmethod
    def get_by_id(self, customer_id: str) -> Optional[Customer]:
        raise NotImplementedError

    @abstractmethod
    def save(self, customer: Customer) -> None:
        raise NotImplementedError