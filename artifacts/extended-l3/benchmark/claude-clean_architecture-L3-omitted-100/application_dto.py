class OrderItemRequest:
    """Data transfer object representing a single requested order line item."""

    def __init__(self, product_id, quantity, unit_price, currency="USD"):
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price
        self.currency = currency


class PlaceOrderRequest:
    """Data transfer object representing an incoming place-order request."""

    def __init__(self, customer_id, customer_name, customer_email, items):
        self.customer_id = customer_id
        self.customer_name = customer_name
        self.customer_email = customer_email
        self.items = items  # list of OrderItemRequest


class PlaceOrderResponse:
    """Data transfer object representing the outcome of placing an order."""

    def __init__(self, order_id, status, total_amount, currency):
        self.order_id = order_id
        self.status = status
        self.total_amount = total_amount
        self.currency = currency