"""Application logic that coordinates order placement."""

from model_order import Order
from model_repository import OrderRepository


class OrderService:
    """Holds the business logic for placing and confirming orders."""

    def __init__(self, repository=None):
        """Wire the service to a repository, defaulting to a fresh one."""
        self._repository = repository or OrderRepository()
        self._next_id = 1

    def place_order(self, customer_email, items):
        """Create, populate, confirm and store a new order."""
        if not customer_email or "@" not in customer_email:
            raise ValueError("a valid customer email is required")
        if not items:
            raise ValueError("an order must contain at least one item")

        order = Order(f"ORD-{self._next_id:04d}", customer_email)
        self._next_id += 1
        for item in items:
            order.add_item(item["sku"], item["quantity"], item["unit_price"])
        order.mark_confirmed()
        self._repository.save(order)
        return order

    def get_order(self, order_id):
        """Look up a single stored order by id."""
        order = self._repository.get(order_id)
        if order is None:
            raise LookupError(f"order {order_id} not found")
        return order

    def list_orders(self):
        """Return every order currently held by the repository."""
        return self._repository.all()