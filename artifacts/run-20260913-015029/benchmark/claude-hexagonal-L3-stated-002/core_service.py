"""Core business logic implementing the order placement use case."""

from core_domain import Order, OrderItem
from core_repository import OrderRepositoryInterface


class OrderService:
    """Business logic service that coordinates order placement.

    properties: core_logic
    """

    def __init__(self, repository: OrderRepositoryInterface):
        self.repository = repository

    def place_order(self, order_id: str, customer_id: str, items_data):
        """Create a new order from raw item data and persist it."""
        order = Order(order_id, customer_id)
        for product_id, quantity, price in items_data:
            order.add_item(OrderItem(product_id, quantity, price))
        order.mark_placed()
        self.repository.save(order)
        return order

    def get_order(self, order_id: str):
        """Fetch a single order by identifier."""
        return self.repository.get(order_id)

    def list_orders(self):
        """List all known orders."""
        return self.repository.list_all()