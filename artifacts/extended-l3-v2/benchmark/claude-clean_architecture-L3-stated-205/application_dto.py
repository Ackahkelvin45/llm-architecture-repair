class PlaceOrderRequest:
    """Data transfer object carrying the raw input required to place an order."""

    def __init__(self, customer_id, items):
        self.customer_id = customer_id
        # items: list of tuples (product_id, quantity, unit_price, currency)
        self.items = items


class PlaceOrderResult:
    """Data transfer object carrying the outcome of the place-order use case."""

    def __init__(self, order_id, status, total_amount, currency):
        self.order_id = order_id
        self.status = status
        self.total_amount = total_amount
        self.currency = currency