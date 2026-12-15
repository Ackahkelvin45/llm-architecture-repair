"""Presentation layer: translates raw request dicts to application DTOs
and back into plain dictionaries suitable for serialization (e.g. JSON).
"""
from dataclasses import asdict
from typing import Any, Dict

from application_service import OrderService
from application_dto import PlaceOrderRequest, OrderItemRequest
from domain_exceptions import DomainError


class OrderController:
    """HTTP-style controller exposing order use cases to external clients.

    Methods accept and return plain dictionaries, simulating serialized
    JSON payloads at the boundary of the system. All domain errors are
    translated into structured error responses.
    """

    def __init__(self, order_service: OrderService):
        self._service = order_service

    def place_order(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        try:
            items = [
                OrderItemRequest(product_id=i["product_id"], quantity=i["quantity"])
                for i in payload.get("items", [])
            ]
            request = PlaceOrderRequest(customer_id=payload["customer_id"], items=items)
            response = self._service.place_order(request)
            return {"status": "ok", "data": asdict(response)}
        except DomainError as exc:
            return {"status": "error", "message": str(exc)}

    def cancel_order(self, order_id: str) -> Dict[str, Any]:
        try:
            response = self._service.cancel_order(order_id)
            return {"status": "ok", "data": asdict(response)}
        except DomainError as exc:
            return {"status": "error", "message": str(exc)}

    def get_order(self, order_id: str) -> Dict[str, Any]:
        try:
            response = self._service.get_order(order_id)
            return {"status": "ok", "data": asdict(response)}
        except DomainError as exc:
            return {"status": "error", "message": str(exc)}