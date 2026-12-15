"""Composition root wiring core classes to concrete adapters.

Only factory functions live here; no behaviour classes.
"""

from core_service import Product, OrderService
from ports_interface import CatalogPort, InventoryPort, OrderRepositoryPort
from adapters_store import (
    InMemoryCatalogAdapter,
    InMemoryInventoryAdapter,
    InMemoryOrderRepositoryAdapter,
)
from adapters_http import HttpOrderAdapter


def build_catalog() -> CatalogPort:
    return InMemoryCatalogAdapter(
        products=[
            Product(sku="WIDGET", name="Widget", price_cents=1500),
            Product(sku="GADGET", name="Gadget", price_cents=2500),
        ]
    )


def build_inventory() -> InventoryPort:
    return InMemoryInventoryAdapter(stock={"WIDGET": 10, "GADGET": 5})


def build_order_repository() -> OrderRepositoryPort:
    return InMemoryOrderRepositoryAdapter()


def build_order_service() -> OrderService:
    return OrderService(
        catalog=build_catalog(),
        inventory=build_inventory(),
        order_repository=build_order_repository(),
    )


def build_http_adapter() -> HttpOrderAdapter:
    return HttpOrderAdapter(order_service=build_order_service())