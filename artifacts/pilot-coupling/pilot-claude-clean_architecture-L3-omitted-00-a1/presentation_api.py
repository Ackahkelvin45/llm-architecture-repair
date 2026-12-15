"""Presentation layer: a controller adapting external requests (e.g. HTTP
JSON payloads) to application-layer DTOs and back."""

from decimal import Decimal
from typing import Any, Dict

from application_service import OrderService
from application_dto import PlaceOrderRequest, PlaceOrderItemDTO
from domain_exceptions import OrderDomainError


class OrderController:
    """Handles incoming requests for the order placement feature.

    This class plays the role of a thin adapter: it knows nothing about
    business rules, only how to translate raw dict payloads into
    application DTOs and how to shape responses (including errors).
    """

    def __init__(self, order_service: OrderService):
        self._order_service = order_service

    def place_order(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle a 'place order' request expressed as a plain dict."""
        try:
            items = [
                PlaceOrderItemDTO(
                    product_id=item["product_id"],
                    name=item["name"],
                    unit_price=Decimal(str(item["unit_price"])),
                    quantity=int(item["quantity"]),
                )
                for item in payload.get("items", [])
            ]
            request = PlaceOrderRequest(
                customer_id=payload["customer_id"],
                currency=payload.get("currency", "USD"),
                items=items,
            )
            response = self._order_service.place_order(request)
            return self._success(response)
        except OrderDomainError as exc:
            return self._error(str(exc))
        except (KeyError, ValueError) as exc:
            return self._error(f"Invalid request payload: {exc}")

    def get_order(self, order_id: str) -> Dict[str, Any]:
        """Handle a 'get order' request."""
        try:
            response = self._order_service.get_order(order_id)
            return self._success(response)
        except OrderDomainError as exc:
            return self._error(str(exc))

    def cancel_order(self, order_id: str) -> Dict[str, Any]:
        """Handle a 'cancel order' request."""
        try:
            response = self._order_service.cancel_order(order_id)
            return self._success(response)
        except OrderDomainError as exc:
            return self._error(str(exc))

    @staticmethod
    def _success(response) -> Dict[str, Any]:
        return {
            "ok": True,
            "data": {
                "order_id": response.order_id,
                "customer_id": response.customer_id,
                "status": response.status,
                "total_amount": str(response.total_amount),
                "currency": response.currency,
            },
        }

    @staticmethod
    def _error(message: str) -> Dict[str, Any]:
        return {"ok": False, "error": message}