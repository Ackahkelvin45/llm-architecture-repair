"""Framework-agnostic request handling around the place-order use case."""

from __future__ import annotations

from typing import Any, Dict, List

from application_service import OrderInput, OrderLineInput, PlaceOrderService, OrderPlacementError
from domain_entity import CustomerId, Money, Sku


class PlaceOrderHandler:
    """Turns a plain mapping payload into a use case invocation and result."""

    def __init__(self, service: PlaceOrderService) -> None:
        self._service = service

    def handle(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Validate `payload`, call the service, and shape the response.

        Returns a dict with either an ``ok`` result or an ``error`` message.
        """
        try:
            request = self._to_input(payload)
        except (KeyError, TypeError, ValueError) as exc:
            return {"ok": False, "error": f"malformed request: {exc}"}

        try:
            result = self._service.place(request)
        except OrderPlacementError as exc:
            return {"ok": False, "error": str(exc)}

        return {
            "ok": True,
            "order_id": result.order_id.value,
            "customer_id": result.customer_id.value,
            "total": result.total.amount,
            "currency": result.total.currency,
            "skus": [line.sku.value for line in result.lines],
        }

    def _to_input(self, payload: Dict[str, Any]) -> OrderInput:
        customer_id = CustomerId(payload["customer_id"])
        raw_lines: List[Dict[str, Any]] = payload["lines"]
        lines = [
            OrderLineInput(
                sku=Sku(item["sku"]),
                quantity=int(item["quantity"]),
                unit_price=Money(int(item.get("unit_price", 0))),
            )
            for item in raw_lines
        ]
        return OrderInput(
            customer_id=customer_id,
            lines=lines,
            discount_code=payload.get("discount_code"),
        )