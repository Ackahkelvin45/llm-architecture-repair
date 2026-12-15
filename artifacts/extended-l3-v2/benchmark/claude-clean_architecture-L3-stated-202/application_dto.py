"""Data transfer objects used at the boundary of the application layer."""


class OrderItemRequest:
    """Represents a single requested line item when placing an order."""

    def __init__(self, sku: str, quantity: int, unit_price_cents: int):
        self.sku = sku
        self.quantity = quantity
        self.unit_price_cents = unit_price_cents


class PlaceOrderRequest:
    """Represents the full input payload required to place a new order."""

    def __init__(self, order_id: str, customer_id: str, items):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items


class OrderResponse:
    """Represents the output returned to callers after an order use case runs."""

    def __init__(self, order_id: str, status: str, total_cents: int, transaction_ref: str = None):
        self.order_id = order_id
        self.status = status
        self.total_cents = total_cents
        self.transaction_ref = transaction_ref