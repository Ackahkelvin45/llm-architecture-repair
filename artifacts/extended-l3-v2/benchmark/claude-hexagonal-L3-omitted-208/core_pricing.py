"""Core module implementing pricing rules used when placing an order."""

from typing import List
from core_domain import OrderItem


class PricingCalculator:
    """Encapsulates pricing and discount rules applied to a collection of
    order items."""

    BULK_DISCOUNT_THRESHOLD = 10
    BULK_DISCOUNT_RATE = 0.05

    def calculate_total(self, items: List[OrderItem]) -> float:
        """Compute the total price for a list of order items, applying a
        bulk discount when the combined quantity crosses the threshold."""
        subtotal = sum(item.subtotal() for item in items)
        total_quantity = sum(item.quantity for item in items)
        if total_quantity >= self.BULK_DISCOUNT_THRESHOLD:
            subtotal *= (1 - self.BULK_DISCOUNT_RATE)
        return round(subtotal, 2)