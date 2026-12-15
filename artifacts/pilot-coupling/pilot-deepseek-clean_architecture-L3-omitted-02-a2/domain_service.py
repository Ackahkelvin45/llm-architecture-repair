"""Domain policies that span more than one entity."""


class OrderPricingService:
    """Applies pricing rules that are independent of persistence."""

    BULK_THRESHOLD = 10
    BULK_DISCOUNT = 0.9
    TAX_RATE = 0.2

    def price(self, order) -> float:
        """Return the taxed, discounted total for an order."""
        base = order.total()
        if order.line.quantity >= self.BULK_THRESHOLD:
            base *= self.BULK_DISCOUNT
        return round(base * (1 + self.TAX_RATE), 2)