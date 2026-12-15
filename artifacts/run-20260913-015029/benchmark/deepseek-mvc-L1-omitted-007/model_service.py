"""Business logic for placing and confirming orders."""

from model_order import Order
from model_repository import OrderRepository


class OrderPlacementService:
    """Coordinate order creation, pricing, and confirmation."""

    def __init__(self, repository: OrderRepository) -> None:
        """Wire the service to a repository for customer and order storage."""
        self._repository = repository
        self._sequence = 0

    def place_order(self, customer_id: str) -> Order:
        """Create a new draft order for an existing customer."""
        if self._repository.get_customer(customer_id) is None:
            raise LookupError(f"unknown customer {customer_id!r}")
        self._sequence += 1
        order = Order(order_id=f"ORD-{self._sequence:04d}", customer_id=customer_id)
        self._repository.save_order(order)
        return order

    def add_item(
        self, order_id: str, product_id: str, quantity: int, unit_price_cents: int
    ) -> Order:
        """Add a line item to a draft order."""
        order = self._require_draft_order(order_id)
        order.add_line(product_id, quantity, unit_price_cents)
        self._repository.save_order(order)
        return order

    def confirm_order(self, order_id: str) -> Order:
        """Confirm a draft order and credit the customer's loyalty balance."""
        order = self._require_draft_order(order_id)
        order.confirm()
        customer = self._repository.get_customer(order.customer_id)
        if customer is not None:
            customer.loyalty_balance_cents += order.total_cents() // 100
        self._repository.save_order(order)
        return order

    def _require_draft_order(self, order_id: str) -> Order:
        """Fetch an order by id and assert it is still editable."""
        order = self._repository.find_order(order_id)
        if order is None:
            raise LookupError(f"unknown order {order_id!r}")
        if order.status != "draft":
            raise ValueError(f"order {order_id!r} is not a draft")
        return order