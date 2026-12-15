"""Input port (driving side) interface for the order placement use case.

This module intentionally has no dependency on the core or adapters layers;
it only defines the contract that driving adapters must fulfil.
"""


class OrderPlacementPort:
    """Abstract port describing operations exposed to driving adapters.

    properties: port
    """

    def place_order(self, order_id: str, customer_id: str, items_data):
        """Place a new order."""
        raise NotImplementedError

    def get_order(self, order_id: str):
        """Retrieve an order by id."""
        raise NotImplementedError

    def list_orders(self):
        """List all orders."""
        raise NotImplementedError