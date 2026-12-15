"""Controller layer translating requests into service calls."""

from model_order import Order
from model_repository import OrderRepository


class OrderController:
    """Controller that maps incoming requests to order business logic."""

    def __init__(self, repository: OrderRepository) -> None:
        """Wire the controller to an order repository."""
        self._repository = repository

    def place_order(self, order_id: str, customer_id: str, items: list) -> dict:
        """Create an order from raw item data and persist it."""
        order = Order(order_id, customer_id)
        for item in items:
            order.add_line(item["product_id"], item["quantity"], item["unit_price"])
        order.mark_placed()
        self._repository.save(order)
        return {"order_id": order.order_id, "status": order.status, "total": order.total()}

    def get_order(self, order_id: str) -> dict:
        """Return a view-friendly dict for the requested order."""
        order = self._repository.get(order_id)
        if order is None:
            raise KeyError(f"order {order_id} not found")
        return {"order_id": order.order_id, "status": order.status, "total": order.total()}

    def list_orders(self) -> list:
        """Return a summary dict for every stored order."""
        return [
            {"order_id": o.order_id, "status": o.status, "total": o.total()}
            for o in self._repository.all()
        ]