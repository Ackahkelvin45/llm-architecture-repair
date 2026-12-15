"""Presentation layer: a simple controller simulating an HTTP API surface.

Translates raw request dictionaries into application DTOs, invokes the
application service, and formats domain/application errors into
API-friendly response dictionaries.
"""

from typing import Dict, Any

from application_service import OrderService
from application_dto import PlaceOrderRequest, OrderItemRequest
from domain_exceptions import DomainError


class OrderController:
    """Handles inbound requests related to order placement and cancellation.

    This class knows nothing about persistence or business rules directly;
    it delegates all real work to the injected OrderService.
    """

    def __init__(self, order_service: OrderService):
        self._service = order_service

    def place_order(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        try:
            items = [
                OrderItemRequest(product_id=i["product_id"], quantity=i["quantity"])
                for i in payload.get("items", [])
            ]
            request = PlaceOrderRequest(
                customer_id=payload["customer_id"],
                street=payload["street"],
                city=payload["city"],
                postal_code=payload["postal_code"],
                country=payload["country"],
                items=items,
            )
            response = self._service.place_order(request)
            return {"status": 201, "body": self._serialize(response)}
        except DomainError as exc:
            return {"status": 400, "body": {"error": str(exc)}}
        except KeyError as exc:
            return {"status": 422, "body": {"error": f"Missing field: {exc}"}}
        except Exception as exc:  # payment failures etc.
            return {"status": 502, "body": {"error": str(exc)}}

    def cancel_order(self, order_id: str) -> Dict[str, Any]:
        try:
            response = self._service.cancel_order(order_id)
            return {"status": 200, "body": self._serialize(response)}
        except DomainError as exc:
            return {"status": 404, "body": {"error": str(exc)}}

    def get_order(self, order_id: str) -> Dict[str, Any]:
        try:
            response = self._service.get_order(order_id)
            return {"status": 200, "body": self._serialize(response)}
        except DomainError as exc:
            return {"status": 404, "body": {"error": str(exc)}}

    @staticmethod
    def _serialize(response) -> Dict[str, Any]:
        return {
            "order_id": response.order_id,
            "customer_id": response.customer_id,
            "status": response.status,
            "currency": response.currency,
            "total_cents": response.total_cents,
            "transaction_id": response.transaction_id,
            "items": [
                {
                    "product_id": item.product_id,
                    "quantity": item.quantity,
                    "unit_price_cents": item.unit_price_cents,
                    "subtotal_cents": item.subtotal_cents,
                }
                for item in response.items
            ],
        }