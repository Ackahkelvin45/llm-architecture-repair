"""Driving port describing the external contract for order placement.

This module is intentionally standalone: it must not import anything
from the core or adapters layers, so it can serve as a stable,
independent contract shared between external callers and the
application core.
"""

from abc import ABC, abstractmethod


class OrderPlacementPort(ABC):
    """Abstract port describing the operations exposed to callers.

    properties: none
    """

    @abstractmethod
    def submit_order(self, order_id: str, customer_id: str, items_data):
        ...

    @abstractmethod
    def fetch_order(self, order_id: str):
        ...