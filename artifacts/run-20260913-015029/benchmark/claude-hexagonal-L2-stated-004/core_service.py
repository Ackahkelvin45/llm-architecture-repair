"""Core service module.

Contains the OrderService, which implements the business logic for the
order-placement feature. The core layer is allowed to depend on the ports
layer (to implement the driving contract) but must never depend on
adapters. It also defines its own output-port interface (OrderRepository)
so that driven adapters can depend directly on a core-defined abstraction
instead of the ports layer.
"""

from abc import ABC, abstractmethod
from typing import Optional

from core_domain import Order
from ports_order_port import OrderPort


class OrderRepository(ABC):
    """Core-defined interface (output port) for order persistence.

    Driven adapters implement this interface directly; it lives in the
    core layer so that a stateful adapter can depend on core-defined
    interfaces only, without importing the ports layer.

    properties: interface
    """

    @abstractmethod
    def save(self, order: Order) -> None:
        """Persist the given order."""
        raise NotImplementedError

    @abstractmethod
    def find_by_id(self, order_id: int) -> Optional[Order]:
        """Retrieve an order by its identifier, or None if not found."""
        raise NotImplementedError

    @abstractmethod
    def find_all(self) -> list:
        """Return all stored orders."""
        raise NotImplementedError


class OrderService(OrderPort):
    """Application/business logic for placing and querying orders.

    Implements the driving port (OrderPort) using a repository that
    satisfies the core-defined OrderRepository interface.
    """

    def __init__(self, repository: OrderRepository):
        self._repository = repository

    def place_order(self, customer_name: str, item: str, quantity: int) -> dict:
        """Create a new order, persist it, and return its dict form."""
        if quantity <= 0:
            raise ValueError("quantity must be a positive integer")
        order = Order(customer_name=customer_name, item=item, quantity=quantity)
        order.confirm()
        self._repository.save(order)
        return order.to_dict()

    def get_order(self, order_id: int) -> dict:
        """Fetch a single order by id, raising KeyError if absent."""
        order = self._repository.find_by_id(order_id)
        if order is None:
            raise KeyError(f"order {order_id} not found")
        return order.to_dict()

    def list_orders(self) -> list:
        """Return dict representations of every stored order."""
        return [order.to_dict() for order in self._repository.find_all()]