"""
Application service containing the order placement business logic.
"""

from core_models import Order


class OrderService:
    """
    Business logic for placing orders.

    properties: stateless
    """

    def __init__(self, repository, inventory):
        self._repository = repository
        self._inventory = inventory
        self._counter = 0

    def place_order(self, customer_id: str, item: str, quantity: int) -> dict:
        """Validate, reserve stock, persist and return the placed order."""
        if quantity <= 0:
            raise ValueError("quantity must be positive")

        reserved = self._inventory.reserve(item, quantity)
        if not reserved:
            raise RuntimeError("insufficient inventory for item: " + item)

        self._counter += 1
        order = Order(
            order_id="ORD-%04d" % self._counter,
            customer_id=customer_id,
            item=item,
            quantity=quantity,
        )
        order.mark_placed()
        self._repository.save(order)

        return {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "item": order.item,
            "quantity": order.total_units(),
            "status": order.status,
        }

    def get_order(self, order_id: str) -> dict | None:
        """Fetch a stored order and return it as a plain mapping."""
        order = self._repository.find(order_id)
        if order is None:
            return None
        return {
            "order_id": order.order_id,
            "customer_id": order.customer_id,
            "item": order.item,
            "quantity": order.total_units(),
            "status": order.status,
        }