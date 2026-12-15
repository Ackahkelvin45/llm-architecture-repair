"""Application service holding the business logic.

This module belongs to the `core` layer. It imports entities and
core-defined interfaces only, never adapters.
"""

from core_entity import InventoryPort, Order, OrderRepositoryPort


class OrderService:
    """Business logic for placing orders.

    Depends on core-defined interfaces (ports) injected at construction.
    """

    def __init__(self, orders: OrderRepositoryPort, inventory: InventoryPort) -> None:
        """Wire the service to its repository and inventory ports."""
        self._orders = orders
        self._inventory = inventory

    def place_order(self, order_id: str, sku: str, quantity: int) -> Order:
        """Validate stock and persist a new order."""
        order = Order(order_id=order_id, sku=sku, quantity=quantity)
        available = self._inventory.available(sku)
        if not order.is_fillable(available):
            order.mark_rejected()
            self._orders.save(order)
            return order
        self._inventory.reserve(sku, quantity)
        order.mark_filled()
        self._orders.save(order)
        return order