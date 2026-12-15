"""Ports of the hexagon.

These abstract interfaces define what the core needs from the outside world
(driven ports) and what the outside world may ask of the core (driving port).
"""

from abc import ABC, abstractmethod

from core_entity import Order


class OrderRepository(ABC):
    """Driven port: persistence of orders, implemented by an adapter."""

    @abstractmethod
    def save(self, order: Order) -> None:
        """Persist the given order."""

    @abstractmethod
    def find_by_id(self, order_id: str) -> Order | None:
        """Return the order with the given id, or None if absent."""


class PaymentGateway(ABC):
    """Driven port: charging a customer, implemented by an adapter."""

    @abstractmethod
    def charge(self, customer_id: str, amount: float) -> str:
        """Charge the customer and return a payment reference."""


class OrderServicePort(ABC):
    """Driving port: the use cases offered by the application to the outside."""

    @abstractmethod
    def place_order(self, order_id: str, customer_id: str, items: list) -> dict:
        """Place an order made of the given items and return a result summary."""