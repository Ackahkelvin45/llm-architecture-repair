class OrderItemRequest:
    """Data transfer object describing a single requested order item."""

    def __init__(self, product_id, quantity, unit_price_amount, currency="USD"):
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price_amount = unit_price_amount
        self.currency = currency


class PlaceOrderRequest:
    """Data transfer object carrying the input required to place an order."""

    def __init__(self, customer_id, items):
        self.customer_id = customer_id
        self.items = items  # list[OrderItemRequest]


class OrderResponse:
    """Data transfer object returned to callers describing an order's current state."""

    def __init__(self, order_id, customer_id, status, total_amount, currency):
        self.order_id = order_id
        self.customer_id = customer_id
        self.status = status
        self.total_amount = total_amount
        self.currency = currency

    def to_dict(self):
        return {
            "order_id": self.order_id,
            "customer_id": self.customer_id,
            "status": self.status,
            "total_amount": self.total_amount,
            "currency": self.currency,
        }