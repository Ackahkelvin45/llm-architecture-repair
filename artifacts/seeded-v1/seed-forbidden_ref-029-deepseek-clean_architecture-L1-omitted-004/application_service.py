"""Application layer: use-case orchestration around domain entities."""

from domain_entity import DomainError, LineItem, Order
from domain_repository import OrderRepository


class OrderService:
    """Application service that coordinates order-placement use cases."""

    def __init__(self, repository: OrderRepository) -> None:
        self._repository = repository

    def create_order(self, order_id: str, customer_id: str) -> Order:
        """Create a new draft order and persist it."""
        order = Order(order_id=order_id, customer_id=customer_id)
        self._repository.save(order)
        return order

    def add_item(
        self, order_id: str, product_id: str, quantity: int, unit_price: float
    ) -> Order:
        """Add a line item to an existing draft order and persist it."""
        order = self._repository.get(order_id)
        order.add_item(
            LineItem(product_id=product_id, quantity=quantity, unit_price=unit_price)
        )
        self._repository.save(order)
        return order

    def place_order(self, order_id: str) -> Order:
        """Place an existing order, returning the updated aggregate."""
        order = self._repository.get(order_id)
        order.place()
        self._repository.save(order)
        return order


__all__ = ["OrderService", "DomainError"]