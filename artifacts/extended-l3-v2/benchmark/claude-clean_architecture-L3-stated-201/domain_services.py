from domain_entities import Order, Money


class PricingService:
    """Domain service encapsulating order pricing and validation rules."""

    MINIMUM_ORDER_AMOUNT = 1

    def calculate_total(self, order: Order) -> Money:
        return order.total()

    def validate_minimum(self, order: Order) -> None:
        total = order.total()
        if total.amount < self.MINIMUM_ORDER_AMOUNT:
            raise ValueError("Order amount below minimum threshold")