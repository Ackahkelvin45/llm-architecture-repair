"""Core-defined repository interface.

Stateful adapters depend on this abstract interface directly instead of
depending on the ports layer, per the architectural constraint that a
stateful adapter must not import the ports layer.
"""

from abc import ABC, abstractmethod
from typing import List, Optional

from core_domain import Order


class OrderRepository(ABC):
    """Abstract persistence interface for Order aggregates.

    This is a core-defined port used purely so that stateful adapters can
    depend on core abstractions rather than on the ports package.
    """

    @abstractmethod
    def save(self, order: Order) -> None:
        raise NotImplementedError

    @abstractmethod
    def get(self, order_id: str) -> Optional[Order]:
        raise NotImplementedError

    @abstractmethod
    def list_all(self) -> List[Order]:
        raise NotImplementedError