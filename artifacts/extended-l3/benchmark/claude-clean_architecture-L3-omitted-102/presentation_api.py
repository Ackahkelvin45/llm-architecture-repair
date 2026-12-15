"""Presentation layer: a simple controller simulating an HTTP API.

Translates plain dict "requests" (as would arrive from a web
framework) into application DTOs, invokes the application service,
and translates results/errors back into plain dict "responses".
"""

from application_service import OrderService
from application_dto import PlaceOrderRequest, OrderItemRequest
from domain_exceptions import (
    DomainError,
    CustomerNotFoundError,
    PaymentFailedError,
    OrderNotFoundError,
)


class OrderController:
    """Handles incoming order-related requests for the API layer.

    This class has no knowledge of persistence or payment details; it
    only depends on the OrderService use case.
    """

    def __init__(self, order_service: OrderService):
        self._order_service = order_service

    def handle_place_order(self, payload: dict) -> dict:
        """Handle a 'place order' request expressed as a plain dict."""
        try:
            items = [
                OrderItemRequest(
                    product_id=i["product_id"],
                    name=i["name"],
                    unit_price=str(i["unit_price"]),
                    quantity=int(i["quantity"]),
                )
                for i in payload.get("items", [])
            ]
            request = PlaceOrderRequest(
                customer_id=payload["customer_id"],
                currency=payload.get("currency", "USD"),
                items=items,
            )
            response = self._order_service.place_order(request)
            return {
                "status_code": 201,
                "body": {
                    "order_id": response.order_id,
                    "status": response.status,
                    "total_amount": response.total_amount,
                    "currency": response.currency,
                },
            }
        except CustomerNotFoundError as exc:
            return {"status_code": 404, "body": {"error": str(exc)}}
        except PaymentFailedError as exc:
            return {"status_code": 402, "body": {"error": str(exc)}}
        except DomainError as exc:
            return {"status_code": 400, "body": {"error": str(exc)}}
        except (KeyError, ValueError) as exc:
            return {"status_code": 422, "body": {"error": f"Invalid input: {exc}"}}

    def handle_get_order_status(self, order_id: str) -> dict:
        """Handle a 'get order status' request."""
        try:
            status = self._order_service.get_order_status(order_id)
            return {"status_code": 200, "body": {"order_id": order_id, "status": status}}
        except OrderNotFoundError as exc:
            return {"status_code": 404, "body": {"error": str(exc)}}