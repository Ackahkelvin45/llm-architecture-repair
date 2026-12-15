"""Ports layer: driving-side use case abstraction.

The ports layer defines contracts that outer adapters can implement or
call against, without depending on core or adapters implementations.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
import core_service


class PlaceOrderPort(ABC):
    """Driving port describing the order-placement use case boundary.

    Any adapter that wants to expose order placement to the outside
    world (HTTP, CLI, messaging, etc.) implements this contract.
    """

    @abstractmethod
    def place_order(self, customer_id: str, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        raise NotImplementedError

    @abstractmethod
    def get_order_summary(self, order_id: str) -> Dict[str, Any]:
        raise NotImplementedError


_SEED_REF = core_service.OrderService
