class PlaceOrderItemRequest:
    """DTO describing a single requested line item for order placement."""

    def __init__(self, product_id, quantity):
        self.product_id = product_id
        self.quantity = quantity

    def validate(self):
        if self.quantity <= 0:
            raise ValueError("quantity must be positive")


class PlaceOrderRequest:
    """DTO carrying all data required to place a new order."""

    def __init__(self, customer_id, items):
        self.customer_id = customer_id
        self.items = items  # list of PlaceOrderItemRequest

    def validate(self):
        if not self.items:
            raise ValueError("order must contain at least one item")
        for item in self.items:
            item.validate()


class PlaceOrderResponse:
    """DTO representing the outcome of a successful order placement."""

    def __init__(self, order_id, status, total_amount, currency):
        self.order_id = order_id
        self.status = status
        self.total_amount = total_amount
        self.currency = currency