"""Composition root wiring the inbound adapter to the application service."""
from adapters_http import HttpOrderController
from adapters_store import InMemoryOrderRepository
from core_order import OrderPolicy
from core_order_service import PlaceOrderService


def build_repository() -> InMemoryOrderRepository:
    return InMemoryOrderRepository()


def build_service(repository: InMemoryOrderRepository) -> PlaceOrderService:
    return PlaceOrderService(repository, OrderPolicy())


def build_controller(repository: InMemoryOrderRepository) -> HttpOrderController:
    service = build_service(repository)
    return HttpOrderController(service.handle)