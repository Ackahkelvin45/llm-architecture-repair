"""Presentation layer: thin request/response adapters over the application
layer. Knows nothing about infrastructure.
"""

from __future__ import annotations

from typing import Dict

from application_service import OrderService, PlaceOrderRequest


class OrderController:
    """Translates inbound requests into application calls and back.

    properties: controller
    """

    def __init__(self, service: OrderService) -> None:
        self._service = service

    def place_order(self, payload: Dict) -> Dict:
        request = PlaceOrderRequest(
            order_id=payload["order_id"],
            customer_id=payload["customer_id"],
            items=[tuple(item) for item in payload["items"]],
        )
        result = self._service.place_order(request)
        return {
            "order_id": result.order_id,
            "total_cents": result.total_cents,
            "currency": result.currency,
            "transaction_ref": result.transaction_ref,
        }

    def get_total(self, order_id: str) -> Dict:
        money = self._service.get_order_total(order_id)
        return {"amount_cents": money.amount_cents, "currency": money.currency}