from dataclasses import asdict

from application_service import OrderService
from application_dto import PlaceOrderRequest, OrderItemDTO
from domain_exceptions import DomainError


class OrderController:
    """Presentation-layer controller exposing order use cases as simple request handlers."""

    def __init__(self, order_service: OrderService):
        self._service = order_service

    def handle_place_order(self, payload: dict) -> dict:
        try:
            items = [OrderItemDTO(**item) for item in payload["items"]]
            request = PlaceOrderRequest(customer_id=payload["customer_id"], items=items)
            response = self._service.place_order(request)
            return {"status_code": 201, "body": asdict(response)}
        except DomainError as exc:
            return {"status_code": 404, "body": {"error": str(exc)}}
        except (KeyError, ValueError) as exc:
            return {"status_code": 400, "body": {"error": str(exc)}}

    def handle_pay_order(self, order_id: str) -> dict:
        try:
            response = self._service.pay_order(order_id)
            return {"status_code": 200, "body": asdict(response)}
        except DomainError as exc:
            return {"status_code": 402, "body": {"error": str(exc)}}

    def handle_cancel_order(self, order_id: str) -> dict:
        try:
            response = self._service.cancel_order(order_id)
            return {"status_code": 200, "body": asdict(response)}
        except DomainError as exc:
            return {"status_code": 409, "body": {"error": str(exc)}}

    def handle_get_order_status(self, order_id: str) -> dict:
        try:
            response = self._service.get_order_status(order_id)
            return {"status_code": 200, "body": asdict(response)}
        except DomainError as exc:
            return {"status_code": 404, "body": {"error": str(exc)}}