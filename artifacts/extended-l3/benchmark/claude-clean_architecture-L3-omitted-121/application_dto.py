class OrderItemRequest:
    """Data transfer object representing a single requested order line item."""

    def __init__(self, product_id, quantity, unit_price, currency="USD"):
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price
        self.currency = currency


class PlaceOrderRequest:
    """Data transfer object carrying the information needed to place an order."""

    def __init__(self, customer_id, items):
        self.customer_id = customer_id
        self.items = items  # list[OrderItemRequest]


class OrderResponse:
    """Data transfer object representing the outward-facing view of an Order."""

    def __init__(self, order_id, customer_id, status, total_amount, currency):
        self.order_id = order_id
        self.customer_id = customer_id
        self.status = status
        self.total_amount = total_amount
        self.currency = currency