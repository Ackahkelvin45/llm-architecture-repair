"""Data transfer objects used at the boundary of the application layer."""


class OrderItemRequest:
    """Data transfer object describing a single requested line item."""

    def __init__(self, product_id, quantity):
        self.product_id = product_id
        self.quantity = quantity


class PlaceOrderRequest:
    """Data transfer object describing an incoming place-order request."""

    def __init__(self, customer_id, items, street, city, zip_code, country):
        self.customer_id = customer_id
        self.items = items  # list[OrderItemRequest]
        self.street = street
        self.city = city
        self.zip_code = zip_code
        self.country = country


class OrderItemResponse:
    """Data transfer object describing a line item within a response."""

    def __init__(self, product_id, product_name, unit_price, quantity, subtotal):
        self.product_id = product_id
        self.product_name = product_name
        self.unit_price = unit_price
        self.quantity = quantity
        self.subtotal = subtotal


class OrderResponse:
    """Data transfer object describing the outcome of an order operation."""

    def __init__(self, order_id, status, total_amount, currency, items):
        self.order_id = order_id
        self.status = status
        self.total_amount = total_amount
        self.currency = currency
        self.items = items