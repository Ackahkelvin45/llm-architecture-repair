"""Thin view/adapter layer exposing order placement over a request/response API.

It translates request dictionaries into service calls and formats the resulting
payloads, keeping transport concerns out of the controller and model.
"""

from typing import Dict, Any

from controller_order_service import OrderService
from model_order import DomainError


class OrderApiView:
    """Adapts OrderService results to simple JSON-like request/response dicts."""

    def __init__(self, service: OrderService) -> None:
        self._service = service

    def handle_place_order(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle a 'place order' request and return a response dict."""
        try:
            payload = self._service.place_order(
                order_id=request["order_id"],
                customer_id=request["customer_id"],
                items=request["items"],
            )
            return {"status_code": 201, "body": payload}
        except KeyError as exc:
            return {"status_code": 400, "body": {"error": f"missing field {exc}"}}
        except DomainError as exc:
            return {"status_code": 409, "body": {"error": str(exc)}}

    def handle_get_order(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle a 'get order' request and return a response dict."""
        try:
            payload = self._service.get_order(request["order_id"])
            return {"status_code": 200, "body": payload}
        except KeyError as exc:
            return {"status_code": 400, "body": {"error": f"missing field {exc}"}}
        except DomainError as exc:
            return {"status_code": 404, "body": {"error": str(exc)}}