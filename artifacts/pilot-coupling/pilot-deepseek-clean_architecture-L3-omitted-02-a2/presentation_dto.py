"""Data transfer objects used by the presentation layer."""


class PlaceOrderRequest:
    """Request payload describing an order to be placed."""

    def __init__(self, customer_id: str, sku: str, quantity: int, unit_price: float):
        self.customer_id = customer_id
        self.sku = sku
        self.quantity = quantity
        self.unit_price = unit_price


class OrderResponse:
    """Response payload describing the outcome of an order placement."""

    def __init__(self, order_id: str, status: str, total: float, message: str = ""):
        self.order_id = order_id
        self.status = status
        self.total = total
        self.message = message

    def to_dict(self) -> dict:
        """Return a plain dict representation for serialisation."""
        return {
            "order_id": self.order_id,
            "status": self.status,
            "total": self.total,
            "message": self.message,
        }