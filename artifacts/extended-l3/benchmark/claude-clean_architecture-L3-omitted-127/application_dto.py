"""Data transfer objects used at the application boundary."""


class OrderItemDTO:
    """Represents an item requested by the caller when placing an order."""

    def __init__(self, product_id: str, quantity: int, unit_price: float):
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price


class PlaceOrderRequest:
    """Input DTO for placing a new order."""

    def __init__(self, customer_id: str, items, currency: str = "USD"):
        self.customer_id = customer_id
        self.items = items  # list of OrderItemDTO
        self.currency = currency


class PlaceOrderResponse:
    """Output DTO returned after successfully placing an order."""

    def __init__(self, order_id: str, status: str, total_amount: float, currency: str):
        self.order_id = order_id
        self.status = status
        self.total_amount = total_amount
        self.currency = currency