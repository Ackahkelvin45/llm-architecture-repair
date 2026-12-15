"""
Core domain models for the order placement feature.

properties: stateful
"""


class Order:
    """
    Domain entity representing a customer order.

    properties: stateful
    """

    def __init__(self, order_id: str, customer_id: str, item: str, quantity: int):
        self.order_id = order_id
        self.customer_id = customer_id
        self.item = item
        self.quantity = quantity
        self.status = "PENDING"

    def mark_placed(self) -> None:
        """Transition the order into the PLACED state."""
        self.status = "PLACED"

    def total_units(self) -> int:
        """Return the number of units requested."""
        return self.quantity