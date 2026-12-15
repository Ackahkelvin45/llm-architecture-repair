"""Data transfer objects exchanged across the ports boundary.

This module belongs to the ports layer and must remain independent of core.
"""


class OrderRequestDTO:
    """Represents an incoming request to place a new order.

    properties: dto
    """

    def __init__(self, order_id, customer_id, items):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items


class OrderResponseDTO:
    """Represents the outcome of an order placement use case.

    properties: dto
    """

    def __init__(self, order_id, status, total):
        self.order_id = order_id
        self.status = status
        self.total = total