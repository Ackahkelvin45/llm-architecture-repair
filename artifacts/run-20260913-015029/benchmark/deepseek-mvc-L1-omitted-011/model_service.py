"""Business rules for order placement.

The service orchestrates the domain model and the repository. It is the
only place where cross-cutting rules (pricing, validation) live.
"""

from model_order import Order, OrderItem
from model_repository import OrderRepository


class OrderService:
    """Coordinates creating and placing orders."""

    def __init__(self, repository: OrderRepository) -> None:
        self._repository = repository

    def create_order(self, customer_id: str) -> Order:
        """Create and store a new draft order for a customer."""
        if not customer_id:
            raise ValueError("customer_id is required")
        order = Order(order_id=self._repository.next_id(), customer_id=customer_id)
        self._repository.save(order)
        return order

    def add_item(self, order_id: str, sku: str, name: str,
                 unit_price_cents: int, quantity: int) -> Order:
        """Add a line item to an existing draft order."""
        order = self._repository.get(order_id)
        if order is None:
            raise LookupError(f"order {order_id} not found")
        order.add_item(OrderItem(sku, name, unit_price_cents, quantity))
        self._repository.save(order)
        return order

    def place_order(self, order_id: str) -> Order:
        """Validate and transition an order into the placed state."""
        order = self._repository.get(order_id)
        if order is None:
            raise LookupError(f"order {order_id} not found")
        order.place()
        self._repository.save(order)
        return order

    def get_order(self, order_id: str) -> Order | None:
        """Look up an order by id."""
        return self._repository.get(order_id)

    def list_orders(self) -> list[Order]:
        """Return all orders currently stored."""
        return self._repository.list_all()