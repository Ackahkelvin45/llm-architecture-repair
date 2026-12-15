"""Core-defined persistence interface (a core-owned abstraction).

This interface is defined inside the core so that any adapter,
including stateful ones, can depend directly on it without needing
to reach into the separate ports layer.
"""

from abc import ABC, abstractmethod
from core_domain import Order


class OrderRepository(ABC):
    """Abstract repository contract owned by the core.

    properties: none
    """

    @abstractmethod
    def save(self, order: Order) -> None:
        ...

    @abstractmethod
    def get(self, order_id: str) -> Order:
        ...

    @abstractmethod
    def list_all(self):
        ...