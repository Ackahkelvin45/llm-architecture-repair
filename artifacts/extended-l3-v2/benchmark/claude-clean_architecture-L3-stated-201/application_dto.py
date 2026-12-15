class PlaceOrderRequest:
    """Data transfer object carrying inbound order placement data."""

    def __init__(self, customer_id, items):
        self.customer_id = customer_id
        self.items = items


class PlaceOrderResult:
    """Data transfer object carrying the outcome of an order placement."""

    def __init__(self, order_id, status, total_amount):
        self.order_id = order_id
        self.status = status
        self.total_amount = total_amount