from domain_entity import Order
from domain_value_objects import Money


class PricingService:
    """Domain service encapsulating pricing and discount business rules."""

    LARGE_ORDER_THRESHOLD = 5
    LARGE_ORDER_DISCOUNT_RATE = 0.10

    def calculate_total_with_discount(self, order: Order) -> Money:
        total = order.total()
        item_count = sum(item.quantity for item in order.items)
        if item_count >= self.LARGE_ORDER_THRESHOLD:
            discount = total.multiply(self.LARGE_ORDER_DISCOUNT_RATE)
            total = Money(round(total.amount - discount.amount, 2), total.currency)
        return total