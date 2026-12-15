"""Core domain module.

Contains the pure business entities and the core-defined repository
interface (output port) that stateful adapters must implement directly.
This module must never import anything from the adapters layer.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import List, Optional
import itertools


_id_counter = itertools.count(1)


@dataclass
class Order:
    """Represents a customer order.

    properties: none
    """

    product_name: str
    quantity: int
    order_id: Optional[int] = None
    status: str = "PENDING"


class OrderNotFoundError(Exception):
    """Raised when an order cannot be located in the repository."""


class OrderValidationError(Exception):
    """Raised when an order fails business validation rules."""


class OrderRepository(ABC):
    """Core-defined output port (interface) for order persistence.

    Any adapter that needs to store orders (including stateful ones)
    must implement this interface directly. This lives in the core so
    that stateful adapters can depend on core abstractions without
    importing the ports layer.

    properties: none
    """

    @abstractmethod
    def save(self, order: Order) -> Order:
        """Persist an order and return it with an assigned id."""
        raise NotImplementedError

    @abstractmethod
    def get(self, order_id: int) -> Order:
        """Retrieve an order by id, raising OrderNotFoundError if missing."""
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> List[Order]:
        """Return all stored orders."""
        raise NotImplementedError


def next_order_id() -> int:
    """Utility to generate sequential order ids (pure domain helper)."""
    return next(_id_counter)