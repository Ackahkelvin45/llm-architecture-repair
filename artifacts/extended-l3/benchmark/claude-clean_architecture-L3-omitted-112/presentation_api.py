"""Presentation layer exposing the order use cases via a simple controller API."""
from decimal import Decimal, InvalidOperation

from application_service import OrderService
from application_dto import PlaceOrderRequestDTO, OrderItemRequestDTO
from domain_exceptions import DomainError


class OrderApiController:
    """Translates raw request dictionaries into application calls and back.

    Simulates an HTTP controller without depending on any web framework.
    """

    def __init__(self, order_service: OrderService):
        self._order_service = order_service

    def place_order(self, payload: dict) -> dict:
        try:
            items = [
                OrderItemRequestDTO(
                    product_id=item["product_id"],
                    name=item["name"],
                    unit_price=self._validate_price(item["unit_price"]),
                    quantity=int(item["quantity"]),
                )
                for item in payload.get("items", [])
            ]
            request = PlaceOrderRequestDTO(
                customer_id=payload["customer_id"],
                currency=payload.get("currency", "USD"),
                items=items,
            )
            response = self._order_service.place_order(request)
            return {"status": 201, "body": self._serialize(response)}
        except DomainError as error:
            return {"status": 400, "body": {"error": str(error)}}
        except (KeyError, ValueError, InvalidOperation) as error:
            return {"status": 422, "body": {"error": f"Invalid request: {error}"}}

    def get_order(self, order_id: str) -> dict:
        try:
            response = self._order_service.get_order(order_id)
            return {"status": 200, "body": self._serialize(response)}
        except DomainError as error:
            return {"status": 404, "body": {"error": str(error)}}

    def cancel_order(self, order_id: str) -> dict:
        try:
            response = self._order_service.cancel_order(order_id)
            return {"status": 200, "body": self._serialize(response)}
        except DomainError as error:
            return {"status": 409, "body": {"error": str(error)}}

    @staticmethod
    def _validate_price(raw_price) -> str:
        Decimal(str(raw_price))  # raises InvalidOperation if malformed
        return str(raw_price)

    @staticmethod
    def _serialize(response) -> dict:
        return {
            "order_id": response.order_id,
            "customer_id": response.customer_id,
            "status": response.status,
            "currency": response.currency,
            "total": response.total,
            "items": [
                {
                    "product_id": item.product_id,
                    "name": item.name,
                    "unit_price": item.unit_price,
                    "quantity": item.quantity,
                    "subtotal": item.subtotal,
                }
                for item in response.items
            ],
        }