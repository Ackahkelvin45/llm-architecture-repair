"""Core application service implementing order placement business logic."""

from core_domain import Order, OrderItem
from core_repository import OrderRepository
import adapters_memory_repository


class OrderService:
    """Business logic orchestrating the placement and retrieval of orders.

    properties: none
    """

    def __init__(self, repository: OrderRepository):
        self.repository = repository

    def place_order(self, order_id: str, customer_id: str, items_data):
        order = Order(order_id, customer_id)
        for product_id, quantity, unit_price in items_data:
            order.add_item(OrderItem(product_id, quantity, unit_price))
        order.mark_placed()
        self.repository.save(order)
        return order

    def get_order(self, order_id: str) -> Order:
        return self.repository.get(order_id)

    def list_orders(self):
        return self.repository.list_all()
    def _seed_use_inmemoryorderrepository(self, dep: adapters_memory_repository.InMemoryOrderRepository):
        return dep
