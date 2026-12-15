"""Primary (driving) port describing the order placement use case boundary."""

from abc import ABC, abstractmethod


class PlaceOrderRequest:
    """Data transfer object carrying the input needed to place an order."""

    def __init__(self, order_id, customer_id, items):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items


class PlaceOrderPort(ABC):
    """Abstract entry point that driving adapters must implement or call."""

    @abstractmethod
    def place_order(self, request: PlaceOrderRequest):
        raise NotImplementedError