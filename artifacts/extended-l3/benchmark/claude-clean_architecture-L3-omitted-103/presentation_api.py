"""Presentation layer controller translating raw HTTP-like payloads to use cases."""
from application_dto import PlaceOrderRequest, OrderItemRequest
from domain_exceptions import DomainError


class OrderApiController:
    """Presentation-layer controller translating raw requests into use case calls."""

    def __init__(self, order_service):
        self._service = order_service

    def handle_place_order(self, payload: dict) -> dict:
        try:
            items = [
                OrderItemRequest(i["product_id"], i["quantity"]) for i in payload.get("items", [])
            ]
            request = PlaceOrderRequest(
                customer_id=payload["customer_id"],
                items=items,
                street=payload["street"],
                city=payload["city"],
                zip_code=payload["zip_code"],
                country=payload["country"],
            )
            response = self._service.place_order(request)
            return {"status_code": 201, "body": self._serialize(response)}
        except DomainError as exc:
            return {"status_code": 400, "body": {"error": str(exc)}}
        except KeyError as exc:
            return {"status_code": 422, "body": {"error": f"Missing field: {exc}"}}

    def handle_get_order(self, order_id) -> dict:
        try:
            response = self._service.get_order(order_id)
            return {"status_code": 200, "body": self._serialize(response)}
        except DomainError as exc:
            return {"status_code": 404, "body": {"error": str(exc)}}

    @staticmethod
    def _serialize(response) -> dict:
        return {
            "order_id": response.order_id,
            "status": response.status,
            "total_amount": response.total_amount,
            "currency": response.currency,
            "items": [
                {
                    "product_id": i.product_id,
                    "product_name": i.product_name,
                    "unit_price": i.unit_price,
                    "quantity": i.quantity,
                    "subtotal": i.subtotal,
                }
                for i in response.items
            ],
        }