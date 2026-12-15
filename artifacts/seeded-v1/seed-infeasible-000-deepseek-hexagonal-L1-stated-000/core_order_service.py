"""Application service holding the order-placement business logic.

Part of the 'core' role. It depends on ports for I/O and on the domain
entities, and never on adapters.
"""

from core_order import Order, OrderError
from ports_order_repository import OrderRepositoryPort
from ports_pricing import PricingPort


class OrderService:
    """Business logic for placing and retrieving customer orders."""

    def __init__(
        self,
        repository: OrderRepositoryPort,
        pricing: PricingPort,
    ) -> None:
        """Wire the service to its outbound port implementations."""
        self._repository = repository
        self._pricing = pricing
        self._counter = 0

    def _next_order_id(self) -> str:
        """Generate a monotonically increasing order identifier."""
        self._counter += 1
        return f"ORD-{self._counter:05d}"

    def place_order(self, customer_email: str, items: list) -> dict:
        """Place an order for the given items, returning its snapshot.

        ``items`` is a list of ``(sku, quantity)`` tuples.
        """
        if not customer_email or "@" not in customer_email:
            raise OrderError("a valid customer email is required")
        if not items:
            raise OrderError("an order needs at least one item")

        order = Order(order_id=self._next_order_id(), customer_email=customer_email)
        for sku, quantity in items:
            if not self._pricing.is_known(sku):
                raise OrderError(f"unknown sku: {sku}")
            order.add_line(sku, quantity, self._pricing.price_cents_for(sku))

        order.place()
        self._repository.save(order.order_id, self._to_payload(order))
        return self._to_payload(order)

    def get_order(self, order_id: str):
        """Return a stored order snapshot, or None when not found."""
        return self._repository.get(order_id)

    def count_orders(self) -> int:
        """Return the number of orders currently stored."""
        return len(self._repository.list_ids())

    @staticmethod
    def _to_payload(order: Order) -> dict:
        """Convert a domain Order into a serialisable snapshot."""
        return {
            "order_id": order.order_id,
            "customer_email": order.customer_email,
            "status": order.status,
            "placed_at": order.placed_at.isoformat() if order.placed_at else None,
            "total_cents": order.total_cents(),
            "lines": [
                {
                    "sku": line.sku,
                    "quantity": line.quantity,
                    "unit_price_cents": line.unit_price_cents,
                    "subtotal_cents": line.subtotal_cents(),
                }
                for line in order.lines
            ],
        }