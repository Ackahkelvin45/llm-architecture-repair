"""Presentation layer exposing the order placement use case over a simple API."""

from application_service import OrderPlacementService, OrderRequest
from typing import Dict, Any, List


class OrderApiController:
    """HTTP-like controller translating requests into application service calls."""

    def __init__(self, service: OrderPlacementService) -> None:
        """Initialise the controller with its use-case service dependency."""
        self._service = service

    def place_order(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle an inbound order placement request and format the response."""
        request = OrderRequest(
            customer_id=payload.get("customer_id", ""),
            sku=payload.get("sku", ""),
            quantity=int(payload.get("quantity", 0)),
            unit_price=float(payload.get("unit_price", 0.0)),
        )
        result = self._service.place_order(request)
        return {
            "order_id": result.order_id,
            "status": result.status,
            "total": result.total,
        }

    def list_orders(self) -> List[Dict[str, Any]]:
        """Return all placed orders in a presentation-friendly format."""
        return [
            {"order_id": o.order_id, "status": o.status, "total": o.total}
            for o in self._service.list_orders()
        ]


class OrderApiRouter:
    """Minimal router mapping endpoint names to controller methods."""

    def __init__(self, controller: OrderApiController) -> None:
        """Store the controller used to dispatch route requests."""
        self._controller = controller

    def dispatch(self, route: str, payload: Dict[str, Any]) -> Any:
        """Dispatch a named route to the appropriate controller handler."""
        if route == "POST /orders":
            return self._controller.place_order(payload)
        if route == "GET /orders":
            return self._controller.list_orders()
        raise ValueError(f"Unknown route: {route}")