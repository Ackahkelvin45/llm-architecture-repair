"""Presentation layer exposing order placement over a simplified request/response API."""

from application_service import OrderService
from application_dto import OrderRequestDTO, OrderResponseDTO


class OrderController:
    """Handles incoming order placement requests and delegates to the application service."""

    def __init__(self, order_service: OrderService):
        self._order_service = order_service

    def handle_place_order(self, payload: dict) -> dict:
        request = OrderRequestDTO(
            customer_id=payload["customer_id"],
            items=payload["items"],
        )
        response: OrderResponseDTO = self._order_service.place_order(request)
        return {
            "order_id": response.order_id,
            "status": response.status,
            "total_amount": response.total_amount,
            "currency": response.currency,
        }