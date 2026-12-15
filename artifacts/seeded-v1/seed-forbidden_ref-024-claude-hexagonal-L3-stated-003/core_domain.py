"""Domain entities for the order placement feature."""


class OrderItem:
    """Represents a single line item within an order.

    properties: none
    """

    def __init__(self, product_id: str, quantity: int, unit_price: float):
        self.product_id = product_id
        self.quantity = quantity
        self.unit_price = unit_price

    def subtotal(self) -> float:
        return self.quantity * self.unit_price


class Order:
    """Represents a customer order aggregate root.

    properties: none
    """

    def __init__(self, order_id: str, customer_id: str, items=None):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items or []
        self.status = "PENDING"

    def add_item(self, item: OrderItem) -> None:
        self.items.append(item)

    def total(self) -> float:
        return sum(item.subtotal() for item in self.items)

    def mark_placed(self) -> None:
        self.status = "PLACED"