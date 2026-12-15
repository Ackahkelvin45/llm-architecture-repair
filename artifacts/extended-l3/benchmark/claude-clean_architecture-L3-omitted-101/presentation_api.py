"""Presentation layer: a controller adapting raw request payloads to
application DTOs and translating results/errors back into plain
dictionaries, as would be done at an HTTP boundary.
"""

from application_dto import PlaceOrderRequest, OrderItemRequest
from application_service import OrderService
from domain_exceptions import DomainError


class OrderApiController:
    """Handles incoming 'place order' requests for the API layer.

    Depends only on the application layer's OrderService, keeping all
    business rules out of the presentation code.
    """

    def __init__(self, order_service: OrderService):
        self._order_service = order_service

    def handle_place_order(self, payload: dict) -> dict:
        try:
            request = self._parse_request(payload)
            response = self._order_service.place_order(request)
            return self._success_body(response)
        except DomainError as error:
            return self._error_body(str(error))
        except (KeyError, ValueError, TypeError) as error:
            return self._error_body(f"Invalid request payload: {error}")

    @staticmethod
    def _parse_request(payload: dict) -> PlaceOrderRequest:
        customer_id = payload["customer_id"]
        raw_items = payload["items"]
        items = [
            OrderItemRequest(product_id=item["product_id"], quantity=item["quantity"])
            for item in raw_items
        ]
        return PlaceOrderRequest(customer_id=customer_id, items=items)

    @staticmethod
    def _success_body(response) -> dict:
        return {
            "status": "success",
            "order_id": response.order_id,
            "order_status": response.status,
            "total_cents": response.total_cents,
            "currency": response.currency,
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

    @staticmethod
    def _error_body(message: str) -> dict:
        return {"status": "error", "message": message}