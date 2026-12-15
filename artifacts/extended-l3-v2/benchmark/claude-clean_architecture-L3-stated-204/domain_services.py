"""Domain services module containing pricing and validation business rules."""

from domain_entities import Order
from domain_value_objects import Money


class PricingService:
    """Domain service responsible for computing order totals and discounts."""

    def calculate_total(self, order: Order) -> Money:
        return order.total()

    def apply_discount(self, total: Money, discount_pct) -> Money:
        discounted_amount = total.amount * (1 - discount_pct)
        return Money(discounted_amount, total.currency)


class OrderValidationService:
    """Domain service validating business invariants for an Order aggregate."""

    def validate(self, order: Order):
        if not order.items:
            raise ValueError("Order must contain at least one item")
        for item in order.items:
            if item.quantity <= 0:
                raise ValueError("Order item quantity must be positive")