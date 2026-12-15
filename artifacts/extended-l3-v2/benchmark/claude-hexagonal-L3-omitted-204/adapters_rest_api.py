"""Driving adapter exposing the order hexagon through a REST-like API."""

from core_services import OrderService
from core_exceptions import OrderDomainError


class OrderApi:
    """Translates simple request dicts into calls on the OrderService."""

    def __init__(self, order_service: OrderService):
        self._service = order_service

    def post_order(self, request: dict) -> dict:
        """Handle order creation requests."""
        try:
            order = self._service.place_order(request["customer_id"], request["items"])
            return {"status": 201, "body": self._serialize(order)}
        except OrderDomainError as exc:
            return {"status": 400, "body": {"error": str(exc)}}

    def get_order(self, order_id: str) -> dict:
        """Handle order retrieval requests."""
        try:
            order = self._service.get_order(order_id)
            return {"status": 200, "body": self._serialize(order)}
        except OrderDomainError as exc:
            return {"status": 404, "body": {"error": str(exc)}}

    def delete_order(self, order_id: str) -> dict:
        """Handle order cancellation requests."""
        try:
            order = self._service.cancel_order(order_id)
            return {"status": 200, "body": self._serialize(order)}
        except OrderDomainError as exc:
            return {"status": 400, "body": {"error": str(exc)}}

    @staticmethod
    def _serialize(order) -> dict:
        """Convert an Order entity into a plain dict payload."""
        return {
            "id": order.id,
            "customer_id": order.customer_id,
            "status": order.status.value,
            "total": order.total_amount(),
            "items": [
                {
                    "product_id": item.product_id,
                    "quantity": item.quantity,
                    "unit_price": item.unit_price,
                }
                for item in order.items
            ],
        }