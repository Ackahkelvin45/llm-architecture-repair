"""Driving (primary) adapter that simulates a REST API surface for order placement."""
from decimal import Decimal
from typing import Dict, Any
from core_domain import Customer, Money
from core_exceptions import DomainError
from core_services import OrderPlacementService


class OrderController:
    """Translates simple HTTP-like request dictionaries into service calls."""

    def __init__(self, service: OrderPlacementService):
        self._service = service

    def handle_place_order(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle a POST /orders style request."""
        try:
            customer = Customer(
                customer_id=request["customer_id"],
                name=request["customer_name"],
                email=request["customer_email"],
            )
            items = [
                (item["product_id"], item["quantity"], Money(Decimal(str(item["unit_price"]))))
                for item in request["items"]
            ]
            order = self._service.place_order(customer, items)
            return {
                "status": 201,
                "order_id": order.order_id,
                "total": str(order.total().amount),
                "order_status": order.status.name,
            }
        except DomainError as exc:
            return {"status": 402, "error": str(exc)}
        except KeyError as exc:
            return {"status": 400, "error": f"missing field {exc}"}

    def handle_get_order(self, order_id: str) -> Dict[str, Any]:
        """Handle a GET /orders/{id} style request."""
        try:
            order = self._service.get_order(order_id)
            return {
                "status": 200,
                "order_id": order.order_id,
                "total": str(order.total().amount),
                "order_status": order.status.name,
            }
        except DomainError as exc:
            return {"status": 404, "error": str(exc)}