"""Application layer: abstract ports the application depends on (no infrastructure imports)."""

from abc import ABC, abstractmethod

from domain_entity import Customer, Order


class CustomerRepository(ABC):
    """Port for persisting and retrieving customers."""

    @abstractmethod
    def add(self, customer: Customer) -> None:
        """Store a new customer."""

    @abstractmethod
    def get(self, customer_id: str) -> Customer | None:
        """Return a customer by id, or None if absent."""


class OrderRepository(ABC):
    """Port for persisting and retrieving orders."""

    @abstractmethod
    def add(self, order: Order) -> None:
        """Store a new order."""

    @abstractmethod
    def get(self, order_id: str) -> Order | None:
        """Return an order by id, or None if absent."""