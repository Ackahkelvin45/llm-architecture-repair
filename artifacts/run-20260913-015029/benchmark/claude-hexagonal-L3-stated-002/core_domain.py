"""Domain entities for the order placement feature (core layer)."""


class OrderItem:
    """Represents a single line item within an order.

    properties: value_object
    """

    def __init__(self, product_id: str, quantity: int, price: float):
        self.product_id = product_id
        self.quantity = quantity
        self.price = price

    def subtotal(self) -> float:
        """Return the subtotal for this item."""
        return self.quantity * self.price


class Order:
    """Represents a customer order aggregate composed of order items.

    properties: aggregate
    """

    def __init__(self, order_id: str, customer_id: str, items=None):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items if items is not None else []
        self.status = "CREATED"

    def add_item(self, item: OrderItem) -> None:
        """Add an item to the order."""
        self.items.append(item)

    def total(self) -> float:
        """Compute the total price of the order."""
        return sum(item.subtotal() for item in self.items)

    def mark_placed(self) -> None:
        """Transition the order status to PLACED."""
        self.status = "PLACED"