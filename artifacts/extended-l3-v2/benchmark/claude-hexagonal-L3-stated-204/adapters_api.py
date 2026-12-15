"""Driving adapter exposing order placement operations as a simple API."""

from typing import Dict, List

from core_service import OrderService
from core_exceptions import OrderValidationError, PaymentDeclinedError


class OrderApi:
    """
    Driving adapter that translates external requests into calls against
    the core OrderService and formats responses for callers.
    """

    def __init__(self, order_service: OrderService):
        self._service = order_service

    def place_order(self, request: Dict) -> Dict:
        try:
            order = self._service.place_order(
                request.get("customer_id"), request.get("items", [])
            )
            return {
                "status": "success",
                "order_id": order.order_id,
                "order_status": order.status,
                "total": order.total().amount,
            }
        except OrderValidationError as exc:
            return {"status": "error", "message": str(exc)}
        except PaymentDeclinedError as exc:
            return {"status": "error", "message": str(exc)}

    def get_order(self, order_id: str) -> Dict:
        order = self._service.get_order(order_id)
        if order is None:
            return {"status": "error", "message": "order not found"}
        return {
            "status": "success",
            "order_id": order.order_id,
            "order_status": order.status,
            "total": order.total().amount,
        }

    def list_orders(self) -> List[Dict]:
        orders = self._service.list_orders()
        return [
            {"order_id": o.order_id, "order_status": o.status, "total": o.total().amount}
            for o in orders
        ]