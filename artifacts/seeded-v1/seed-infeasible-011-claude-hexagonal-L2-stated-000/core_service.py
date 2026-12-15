"""core_service.py"""
import uuid
from core_domain import Order, OrderItem, OrderRepository, OrderNotFoundError
import adapters_repository


class OrderService:
    """
    Application service implementing the order placement business logic.

    properties: application-service
    """

    def __init__(self, repository: OrderRepository):
        self._repository = repository

    def place_order(self, customer_id, items_data):
        items = [
            OrderItem(
                product_id=item["product_id"],
                quantity=item["quantity"],
                unit_price=item["unit_price"],
            )
            for item in items_data
        ]
        if not items:
            raise ValueError("Order must contain at least one item")

        order_id = str(uuid.uuid4())
        order = Order(order_id=order_id, customer_id=customer_id, items=items)
        self._repository.save(order)
        return order

    def get_order(self, order_id):
        order = self._repository.get(order_id)
        if order is None:
            raise OrderNotFoundError(f"Order {order_id} not found")
        return order

    def list_orders(self):
        return self._repository.list_all()


_SEED_REF = adapters_repository.InMemoryOrderRepository
