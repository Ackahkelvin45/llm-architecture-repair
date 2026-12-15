"""Controllers translating input data into service calls and view models."""

from model_service import OrderPlacementService


class OrderController:
    """Handle order-related requests coming from the view layer."""

    def __init__(self, service: OrderPlacementService) -> None:
        """Wire the controller to its order placement service."""
        self._service = service

    def create_order(self, customer_id: str) -> dict:
        """Handle a request to create a draft order for a customer."""
        order = self._service.place_order(customer_id)
        return {
            "ok": True,
            "order_id": order.order_id,
            "status": order.status,
            "total_cents": order.total_cents(),
        }

    def add_item(
        self, order_id: str, product_id: str, quantity: int, unit_price_cents: int
    ) -> dict:
        """Handle a request to add an item to an order."""
        order = self._service.add_item(order_id, product_id, quantity, unit_price_cents)
        return {
            "ok": True,
            "order_id": order.order_id,
            "status": order.status,
            "total_cents": order.total_cents(),
        }

    def checkout(self, order_id: str) -> dict:
        """Handle a request to confirm an order."""
        order = self._service.confirm_order(order_id)
        return {
            "ok": True,
            "order_id": order.order_id,
            "status": order.status,
            "total_cents": order.total_cents(),
        }