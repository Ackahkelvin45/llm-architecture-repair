"""Input port (driving port) definitions for the order placement use case.

This module belongs to the ports layer and must remain independent from
both the core and adapters layers; it only declares abstract contracts.
"""
from abc import ABC, abstractmethod
from typing import List, Dict, Any


class PlaceOrderPort(ABC):
    """Abstract input port describing the order placement use case.

    properties: interface
    """

    @abstractmethod
    def place_order(self, customer_id: str, items: List[Dict[str, Any]]) -> int:
        ...

    @abstractmethod
    def get_order_summary(self, order_id: int) -> Dict[str, Any]:
        ...