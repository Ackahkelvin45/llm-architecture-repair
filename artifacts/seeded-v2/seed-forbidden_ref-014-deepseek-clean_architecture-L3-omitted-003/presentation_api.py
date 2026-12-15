"""Presentation layer: adapts external requests to application use cases."""
from domain_entity import OrderRequest, OrderResult
from application_service import OrderService
import infrastructure_store


class OrderApi:
    """Thin HTTP-like interface translating raw input into use-case calls."""

    def __init__(self, service: OrderService) -> None:
        self._service = service

    def place_order(self, raw: dict) -> dict:
        """Validate raw payload, invoke the service, and render a response."""
        try:
            request = OrderRequest(
                customer_id=str(raw["customer_id"]),
                sku=str(raw["sku"]),
                quantity=int(raw["quantity"]),
                unit_price=float(raw["unit_price"]),
            )
        except (KeyError, TypeError, ValueError) as exc:
            return {"status": "error", "message": f"invalid request: {exc}"}

        result: OrderResult = self._service.place_order(request)

        if not result.accepted:
            return {"status": "rejected", "reason": result.reason}

        return {
            "status": "created",
            "order_id": result.order_id,
            "total": result.total,
        }
    def _seed_use_inmemoryorderrepository(self, dep: infrastructure_store.InMemoryOrderRepository):
        return dep
