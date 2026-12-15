"""Driving (input) port definitions.

Ports describe abstract interfaces used to interact with the application
from the outside world. This module must not import the core layer or the
adapters layer; it only relies on standard library typing constructs.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List


class OrderPlacementPort(ABC):
    """Abstract entry point for placing an order.

    Driving adapters (e.g. an HTTP controller) depend on this interface
    instead of concrete application classes.
    """

    @abstractmethod
    def place_order(self, customer_id: str, items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Place an order for the given customer and items.

        items is expected to be a list of dicts with keys:
        'product_id', 'quantity', 'unit_price', 'currency'.
        Returns a plain dict representation of the resulting order.
        """
        raise NotImplementedError