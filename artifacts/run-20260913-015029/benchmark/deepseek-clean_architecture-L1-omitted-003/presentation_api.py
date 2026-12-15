"""Presentation layer: a thin console/RPC-style entry point over the service."""

import json
from typing import Any, Dict

from application_service import OrderService
from infrastructure_store import InMemoryOrderRepository
from domain_entity import DomainError


class OrderApi:
    """Adapters that translate simple dict requests into service calls."""

    def __init__(self, service: OrderService) -> None:
        self._service = service

    def handle(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Dispatch a request dict and return a JSON-serialisable response."""
        action = request.get("action")
        try:
            if action == "create_order":
                order = self._service.create_order(
                    request["order_id"], request["customer_id"])
                return {"status": "ok", "order_id": order.order_id}
            if action == "add_item":
                self._service.add_item(
                    request["order_id"], request["sku"], request["quantity"],
                    request["unit_price_cents"], request.get("currency", "USD"))
                return {"status": "ok"}
            if action == "place_order":
                result = self._service.place_order(request["order_id"])
                return {"status": "ok", "result": result.__dict__}
            return {"status": "error", "message": f"Unknown action {action!r}"}
        except (DomainError, KeyError) as exc:
            return {"status": "error", "message": str(exc)}


def build_default_api() -> OrderApi:
    """Wire up the object graph: repository -> service -> api."""
    repository = InMemoryOrderRepository()
    service = OrderService(repository)
    return OrderApi(service)


if __name__ == "__main__":
    api = build_default_api()
    print(json.dumps(api.handle({
        "action": "create_order", "order_id": "o1", "customer_id": "c1"})))
    print(json.dumps(api.handle({
        "action": "add_item", "order_id": "o1", "sku": "widget",
        "quantity": 3, "unit_price_cents": 250})))
    print(json.dumps(api.handle({"action": "place_order", "order_id": "o1"})))