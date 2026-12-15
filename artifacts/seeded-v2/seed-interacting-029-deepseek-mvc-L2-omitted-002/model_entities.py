"""Domain model entities for the order placement feature."""


class Order:
    """Represents a customer order with line items and a lifecycle status."""

    def __init__(self, order_id, customer_email):
        """Create an empty order for the given customer."""
        if not customer_email or "@" not in customer_email:
            raise ValueError("A valid customer email is required")
        self.order_id = order_id
        self.customer_email = customer_email
        self.items = []
        self.status = "draft"

    def add_item(self, sku, quantity, unit_price):
        """Add a line item to the order and recalculate totals."""
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        if unit_price < 0:
            raise ValueError("Unit price cannot be negative")
        self.items.append(
            {"sku": sku, "quantity": quantity, "unit_price": unit_price}
        )

    def total(self):
        """Return the monetary total of all line items."""
        return round(
            sum(item["quantity"] * item["unit_price"] for item in self.items), 2
        )

    def place(self):
        """Transition the order into the placed state."""
        if not self.items:
            raise ValueError("Cannot place an order with no items")
        if self.status == "placed":
            raise ValueError("Order has already been placed")
        self.status = "placed"
        return self

    def to_dict(self):
        """Serialise the order to a plain dictionary for the view layer."""
        return {
            "order_id": self.order_id,
            "customer_email": self.customer_email,
            "items": list(self.items),
            "total": self.total(),
            "status": self.status,
        }