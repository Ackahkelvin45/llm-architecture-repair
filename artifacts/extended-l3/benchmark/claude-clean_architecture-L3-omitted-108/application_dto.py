"""Data transfer objects used at the application boundary."""


class OrderItemRequest:
    """Input DTO describing a single requested line item."""

    def __init__(self, product_id, quantity):
        self.product_id = product_id
        self.quantity = quantity


class PlaceOrderRequest:
    """Input DTO for placing a new order."""

    def __init__(self, customer_id, items):
        self.customer_id = customer_id
        self.items = items  # list[OrderItemRequest]


class OrderItemResponse:
    """Output DTO describing a persisted line item."""

    def __init__(self, product_id, quantity, unit_price, line_total):
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price
        self.line_total = line_total


class OrderResponse:
    """Output DTO describing the state of an order after an operation."""

    def __init__(self, order_id, customer_id, status, items, total):
        self.order_id = order_id
        self.customer_id = customer_id
        self.status = status
        self.items = items  # list[OrderItemResponse]
        self.total = total