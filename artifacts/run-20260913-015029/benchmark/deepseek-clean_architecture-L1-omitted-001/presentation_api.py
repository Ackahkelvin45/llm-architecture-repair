"""Presentation layer: composition root and API surface."""

from typing import Dict, List

from application_service import OrderPlacementService
from domain_entity import DomainError
from infrastructure_store import FakePaymentGateway, InMemoryOrderRepository


class OrderApi:
    """Thin presentation adapter exposing order operations as methods.

    Responsible for wiring dependencies and translating raw input into
    application-layer calls, returning plain response dictionaries.
    """

    def __init__(self) -> None:
        repository = InMemoryOrderRepository()
        payments = FakePaymentGateway()
        self._service = OrderPlacementService(repository, payments)

    def post_order(self, payload: Dict) -> Dict:
        """Handle a place-order request and return a serialised order."""
        try:
            order = self._service.place_order(
                customer_id=payload["customer_id"],
                raw_items=payload["items"],
                currency=payload.get("currency", "USD"),
            )
        except DomainError as exc:
            return {"ok": False, "error": str(exc)}
        return {"ok": True, "order": self._serialise(order)}

    def get_order(self, order_id: str) -> Dict:
        """Handle a get-order request."""
        try:
            order = self._service.get_order(order_id)
        except DomainError as exc:
            return {"ok": False, "error": str(exc)}
        return {"ok": True, "order": self._serialise(order)}

    @staticmethod
    def _serialise(order) -> Dict:
        """Convert a domain aggregate into a transport-friendly dict."""
        return {
            "id": str(order.id),
            "customer_id": order.customer_id,
            "status": order.status,
            "currency": order.currency,
            "total": order.total,
            "items": [
                {
                    "product_id": item.product_id,
                    "name": item.name,
                    "quantity": item.quantity,
                    "subtotal": item.subtotal,
                }
                for item in order.items
            ],
        }


def _demo() -> None:
    """Exercise the stack end to end without external dependencies."""
    api = OrderApi()
    response = api.post_order(
        {
            "customer_id": "cust-42",
            "items": [
                {"product_id": "p1", "name": "Widget", "unit_price": 9.99, "quantity": 2},
                {"product_id": "p2", "name": "Gadget", "unit_price": 24.50, "quantity": 1},
            ],
        }
    )
    print(response)
    if response["ok"]:
        print(api.get_order(response["order"]["id"]))


if __name__ == "__main__":
    _demo()