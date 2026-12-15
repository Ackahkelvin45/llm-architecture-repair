class OrderItemRequest:
    """Data transfer object describing a single requested order line item."""

    def __init__(self, product_id: str, quantity: int):
        self.product_id = product_id
        self.quantity = quantity


class PlaceOrderRequest:
    """Data transfer object encapsulating an incoming request to place an order."""

    def __init__(self, customer_id: str, items):
        self.customer_id = customer_id
        self.items = items  # list[OrderItemRequest]


class OrderResponse:
    """Data transfer object representing an order returned to outer layers."""

    def __init__(self, order_id, customer_id, status, total_amount, currency, items):
        self.order_id = order_id
        self.customer_id = customer_id
        self.status = status
        self.total_amount = total_amount
        self.currency = currency
        self.items = items