"""Core domain module: order entities and value objects."""


class OrderItem:
    """A single line item on an order.

    properties: immutable
    """

    def __init__(self, sku: str, quantity: int, unit_price_cents: int) -> None:
        self.sku = sku
        self.quantity = quantity
        self.unit_price_cents = unit_price_cents

    def subtotal_cents(self) -> int:
        """Return the line subtotal in cents."""
        return self.quantity * self.unit_price_cents


class Order:
    """Aggregate root representing a customer order.

    properties: stateful
    """

    def __init__(self, order_id: str, customer_id: str) -> None:
        self.order_id = order_id
        self.customer_id = customer_id
        self.items: list[OrderItem] = []
        self.placed = False

    def add_item(self, item: OrderItem) -> None:
        """Add a line item to the order."""
        if self.placed:
            raise ValueError("cannot modify a placed order")
        self.items.append(item)

    def total_cents(self) -> int:
        """Return the order total in cents."""
        return sum(item.subtotal_cents() for item in self.items)

    def mark_placed(self) -> None:
        """Mark the order as placed."""
        if self.placed:
            raise ValueError("order already placed")
        self.placed = True


class OrderRepositoryPort:
    """Core-defined persistence interface implemented by adapters.

    properties: interface
    """

    def save(self, order: Order) -> None:
        """Persist an order."""
        raise NotImplementedError

    def find(self, order_id: str) -> Order | None:
        """Retrieve an order by id."""
        raise NotImplementedError

    def next_id(self) -> str:
        """Allocate the next order id."""
        raise NotImplementedError


class PaymentGatewayPort:
    """Core-defined payment interface implemented by adapters.

    properties: interface
    """

    def charge(self, customer_id: str, amount_cents: int) -> bool:
        """Charge the customer and report success."""
        raise NotImplementedError