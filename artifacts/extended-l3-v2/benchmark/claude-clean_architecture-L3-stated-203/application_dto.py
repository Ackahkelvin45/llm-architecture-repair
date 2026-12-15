"""Data transfer objects used to cross the application boundary."""


class OrderRequestDTO:
    """Represents an incoming request to place an order, decoupled from domain types."""

    def __init__(self, customer_id: str, items):
        self.customer_id = customer_id
        # items: list of (product_id, quantity, unit_price_amount, currency)
        self.items = items


class OrderResponseDTO:
    """Represents the outgoing result of an order placement attempt."""

    def __init__(self, order_id: str, status: str, total_amount: float, currency: str):
        self.order_id = order_id
        self.status = status
        self.total_amount = total_amount
        self.currency = currency