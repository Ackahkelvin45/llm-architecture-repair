from core_exceptions import InvalidOrderError


class OrderValidator:
    """Encapsulates the business rules used to validate incoming order requests."""

    MAX_ITEMS = 50

    def validate(self, customer_id, items):
        if not customer_id:
            raise InvalidOrderError("A customer id is required to place an order.")
        if not items:
            raise InvalidOrderError("An order must contain at least one item.")
        if len(items) > self.MAX_ITEMS:
            raise InvalidOrderError(f"An order cannot exceed {self.MAX_ITEMS} items.")
        for item in items:
            quantity = item.get("quantity", 0)
            unit_price = item.get("unit_price", 0)
            if quantity <= 0:
                raise InvalidOrderError("Item quantity must be positive.")
            if unit_price <= 0:
                raise InvalidOrderError("Item unit price must be positive.")