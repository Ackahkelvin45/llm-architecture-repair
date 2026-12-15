"""Ports: interfaces the domain offers and requires from the outside world."""

from __future__ import annotations

from abc import ABC, abstractmethod

from core_domain import Order


class OrderRepositoryPort(ABC):
    """Driven port for persisting and retrieving orders."""

    @abstractmethod
    def save(self, order: Order) -> None:
        """Persist the given order."""

    @abstractmethod
    def find_by_id(self, order_id: str) -> Order | None:
        """Return the order with the given id, or None."""


class PaymentGatewayPort(ABC):
    """Driven port for charging a customer for an order."""

    @abstractmethod
    def charge(self, customer_id: str, amount: float) -> str:
        """Charge the amount and return a transaction reference."""


class OrderServicePort(ABC):
    """Driving port describing the order use cases."""

    @abstractmethod
    def place_order(self, order_id: str, customer_id: str, items: list[tuple[str, int, float]]) -> float:
        """Place an order and return the charged total."""