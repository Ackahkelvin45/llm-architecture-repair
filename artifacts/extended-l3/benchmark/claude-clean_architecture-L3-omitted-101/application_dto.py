"""Data Transfer Objects used at the application boundary."""


class OrderItemRequest:
    """Represents a single requested line item in an incoming request."""

    def __init__(self, product_id: str, quantity: int):
        self.product_id = product_id
        self.quantity = quantity


class PlaceOrderRequest:
    """Represents the full incoming request to place a new order."""

    def __init__(self, customer_id: str, items):
        self.customer_id = customer_id
        self.items = list(items)


class OrderItemResponse:
    """Represents a single line item within an outgoing order response."""

    def __init__(self, product_id: str, quantity: int, unit_price_cents: int, subtotal_cents: int):
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price_cents = unit_price_cents
        self.subtotal_cents = subtotal_cents


class PlaceOrderResponse:
    """Represents the outgoing result of successfully placing an order."""

    def __init__(self, order_id: str, status: str, total_cents: int, currency: str, items):
        self.order_id = order_id
        self.status = status
        self.total_cents = total_cents
        self.currency = currency
        self.items = list(items)