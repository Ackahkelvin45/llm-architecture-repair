class OrderItemRequest:
    """Data transfer object representing one requested item line in an order."""

    def __init__(self, product_id, name, unit_price, quantity):
        self.product_id = product_id
        self.name = name
        self.unit_price = unit_price
        self.quantity = quantity


class PlaceOrderRequest:
    """Data transfer object carrying all data required to place a new order."""

    def __init__(self, customer_id, street, city, postal_code, country, items, currency="USD"):
        self.customer_id = customer_id
        self.street = street
        self.city = city
        self.postal_code = postal_code
        self.country = country
        self.items = items
        self.currency = currency


class OrderResponse:
    """Data transfer object representing the outcome of an order-related use case."""

    def __init__(self, order_id, status, total_amount, currency):
        self.order_id = order_id
        self.status = status
        self.total_amount = total_amount
        self.currency = currency

    def __repr__(self):
        return f"OrderResponse(id={self.order_id}, status={self.status}, total={self.total_amount} {self.currency})"