"""Driving adapter that translates simple requests into use-case calls."""

from typing import List

from ports_interfaces import OrderPlacementPort
from adapters_memory import InMemoryOrderRepository


class OrderHttpController:
    """A driving adapter exposing order placement over a transport."""

    def __init__(self, service: OrderPlacementPort) -> None:
        self._service = service

    def handle_place_order(self, payload: dict) -> dict:
        """Handle a placement request payload and return a response dict."""
        try:
            order_id = self._service.place_order(
                customer_id=payload["customer_id"],
                items=payload["items"],
            )
            return {"status": 201, "order_id": order_id}
        except (KeyError, ValueError, LookupError) as exc:
            return {"status": 400, "error": str(exc)}

    def handle_list_orders(
        self, repository: InMemoryOrderRepository
    ) -> List[dict]:
        """Handle a request listing orders as serialisable dicts."""
        return [
            {
                "order_id": o.order_id,
                "customer_id": o.customer_id,
                "total": o.total(),
                "status": o.status,
            }
            for o in repository.list_all()
        ]