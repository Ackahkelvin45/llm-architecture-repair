"""Driving adapter that exposes the order placement use case as an API."""

from ports_input import PlaceOrderPort
from ports_dto import OrderRequestDTO, OrderResponseDTO
from core_service import OrderService


class OrderApiAdapter(PlaceOrderPort):
    """Simulated HTTP-facing adapter translating requests into service calls.

    properties: stateless
    """

    def __init__(self, order_service: OrderService):
        self._order_service = order_service

    def place_order(self, request: OrderRequestDTO) -> OrderResponseDTO:
        order = self._order_service.place_order(
            request.order_id, request.customer_id, request.items
        )
        return OrderResponseDTO(order.order_id, order.status, order.total())