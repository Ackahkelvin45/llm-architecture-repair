"""Domain model for order placement."""


class Order:
    """Represents a customer order with line items and lifecycle state."""

    def __init__(self, order_id, customer_email):
        """Create a new pending order for the given customer."""
        self.order_id = order_id
        self.customer_email = customer_email
        self.items = []
        self.status = "pending"

    def add_item(self, sku, quantity, unit_price):
        """Append a line item to the order after validating its values."""
        if quantity <= 0:
            raise ValueError("quantity must be positive")
        if unit_price < 0:
            raise ValueError("unit_price must be non-negative")
        self.items.append({"sku": sku, "quantity": quantity, "unit_price": unit_price})

    def total(self):
        """Compute the total price across all line items."""
        return round(sum(i["quantity"] * i["unit_price"] for i in self.items), 2)

    def mark_confirmed(self):
        """Transition the order into the confirmed state."""
        if not self.items:
            raise ValueError("cannot confirm an empty order")
        self.status = "confirmed"

    def to_dict(self):
        """Return a plain dictionary representation of the order."""
        return {
            "order_id": self.order_id,
            "customer_email": self.customer_email,
            "items": list(self.items),
            "status": self.status,
            "total": self.total(),
        }