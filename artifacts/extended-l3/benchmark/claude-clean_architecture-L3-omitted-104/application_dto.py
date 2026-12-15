class OrderItemRequest:
    """Input DTO describing a requested product and quantity within an order request."""

    def __init__(self, product_id, quantity):
        self.product_id = product_id
        self.quantity = quantity


class PlaceOrderRequest:
    """Input DTO carrying all data required to place a new order."""

    def __init__(self, customer_id, items):
        self.customer_id = customer_id
        self.items = items  # list[OrderItemRequest]


class OrderItemResponse:
    """Output DTO describing a single confirmed order line."""

    def __init__(self, product_id, quantity, unit_price, line_total):
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price
        self.line_total = line_total


class OrderResponse:
    """Output DTO returned to callers after an order has been processed."""

    def __init__(self, order_id, customer_id, status, total, items):
        self.order_id = order_id
        self.customer_id = customer_id
        self.status = status
        self.total = total
        self.items = items  # list[OrderItemResponse]