"""Composition root: builds the object graph and exposes the controller.

This is a wiring module holding factory functions only; it is the single
place allowed to depend on both application and infrastructure.
"""
from application_service import OrderPlacementService
from infrastructure_store import (
    InMemoryOrderRepository,
    SequentialIdGenerator,
    StaticPricingGateway,
)
from presentation_api import OrderController


def build_controller() -> OrderController:
    """Wire adapters into the application service and return the controller."""
    repository = InMemoryOrderRepository()
    pricing = StaticPricingGateway()
    ids = SequentialIdGenerator()
    service = OrderPlacementService(repository, pricing, ids)
    return OrderController(service)


def build_app() -> dict:
    """Minimal 'app' object carrying the controller."""
    return {"controller": build_controller()}


if __name__ == "__main__":  # pragma: no cover - manual smoke test
    controller = build_controller()
    print(controller.place_order({"customer_id": "c1", "sku": "WIDGET", "quantity": 3}))
    print(controller.get_order("ORD-00001"))