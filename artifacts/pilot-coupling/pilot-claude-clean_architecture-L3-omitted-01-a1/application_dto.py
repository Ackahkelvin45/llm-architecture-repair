"""Data Transfer Objects used to move data across the application boundary."""


class OrderItemDTO:
    """Plain data carrier describing a requested order line item."""

    def __init__(self, product_id: str, quantity: int):
        self.product_id = product_id
        self.quantity = quantity


class PlaceOrderRequest:
    """Input DTO for the place-order use case."""

    def __init__(self, customer_id: str, items, street: str, city: str,
                 postal_code: str, country: str):
        self.customer_id = customer_id
        self.items = items  # list of OrderItemDTO
        self.street = street
        self.city = city
        self.postal_code = postal_code
        self.country = country


class OrderResponse:
    """Output DTO summarizing the result of a placed order."""

    def __init__(self, order_id: str, customer_id: str, status: str,
                 total_amount: float, currency: str):
        self.order_id = order_id
        self.customer_id = customer_id
        self.status = status
        self.total_amount = total_amount
        self.currency = currency

    def to_dict(self) -> dict:
        """Serialize the response into a plain dictionary."""
        return {
            "order_id": self.order_id,
            "customer_id": self.customer_id,
            "status": self.status,
            "total_amount": self.total_amount,
            "currency": self.currency,
        }