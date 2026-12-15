"""Business logic (domain service) for placing orders.

This service orchestrates domain rules. It depends only on the
outbound ports it needs, not on any concrete adapter.
"""

from core_entity import Order


class OrderService:
    """Application/domain service that encodes order placement rules.

    Collaborators are supplied through the constructor as ports, so the
    service stays independent of persistence and transport details.
    """

    def __init__(self, order_repository, inventory_port, pricing_port) -> None:
        """Wire the service to its outbound ports."""
        self._orders = order_repository
        self._inventory = inventory_port
        self._pricing = pricing_port

    def place_order(self, order_id: str, sku: str, quantity: int):
        """Place an order after checking stock and pricing.

        Returns the persisted Order. Raises ValueError when a business
        rule is violated.
        """
        order = Order(order_id, sku, quantity)

        if not self._inventory.is_available(sku, quantity):
            raise ValueError(f"SKU {sku} is not available in the requested quantity")

        unit_price = self._pricing.unit_price(sku)
        total = order.total_price(unit_price)

        self._inventory.reserve(sku, quantity)
        order.mark_placed()
        self._orders.save(order, total)
        return order