"""Presentation layer: a thin controller exposing the order use case."""

from typing import Any, Dict

from application_service import OrderService
from domain_entity import DomainError
import infrastructure_store


class OrderController:
    """Presentation-layer entry point translating requests to service calls."""

    def __init__(self, service: OrderService) -> None:
        self._service = service
        self._seed_inmemoryorderstore = infrastructure_store.InMemoryOrderStore()

    def create_order(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle an order-creation request."""
        try:
            order = self._service.create_order(
                order_id=payload["order_id"], customer_id=payload["customer_id"]
            )
            return {"status": "ok", "order_id": order.order_id, "state": order.status}
        except (KeyError, DomainError) as exc:
            return {"status": "error", "message": str(exc)}

    def add_item(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle an add-line-item request."""
        try:
            order = self._service.add_item(
                order_id=payload["order_id"],
                product_id=payload["product_id"],
                quantity=payload["quantity"],
                unit_price=payload["unit_price"],
            )
            return {"status": "ok", "total": order.total(), "items": len(order.items)}
        except (KeyError, DomainError) as exc:
            return {"status": "error", "message": str(exc)}

    def place_order(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle an order-placement request."""
        try:
            order = self._service.place_order(order_id=payload["order_id"])
            return {
                "status": "ok",
                "order_id": order.order_id,
                "state": order.status,
                "total": order.total(),
            }
        except (KeyError, DomainError) as exc:
            return {"status": "error", "message": str(exc)}
    def _seed_get_inmemoryorderstore(self):
        return self._seed_inmemoryorderstore
