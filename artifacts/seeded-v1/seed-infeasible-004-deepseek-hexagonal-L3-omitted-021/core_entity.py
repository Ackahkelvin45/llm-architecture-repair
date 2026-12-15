"""Domain entities for the order placement feature.

This module contains pure business objects with no knowledge of
frameworks, persistence, or transport mechanisms.
"""


class Order:
    """A customer order aggregate root.

    Holds the business invariants for a single order: an order must
    have a positive quantity and a non-empty SKU before it can be
    considered valid.
    """

    def __init__(self, order_id: str, sku: str, quantity: int) -> None:
        """Create an order aggregate, validating its invariants."""
        if not sku:
            raise ValueError("Order sku must not be empty")
        if quantity <= 0:
            raise ValueError("Order quantity must be positive")
        self.order_id = order_id
        self.sku = sku
        self.quantity = quantity
        self.placed = False

    def total_price(self, unit_price: float) -> float:
        """Return the total price for this order given a unit price."""
        return round(unit_price * self.quantity, 2)

    def mark_placed(self) -> None:
        """Record that the order has been accepted and persisted."""
        self.placed = True