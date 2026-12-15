"""Composition root wiring adapters, services, and presentation together."""

from __future__ import annotations

from application_handler import PlaceOrderHandler
from application_service import PlaceOrderService
from domain_entity import CustomerId, Money, Product, Sku
from domain_policy import PercentDiscountPolicy, PricingPolicy
from infrastructure_unitofwork import InMemoryUnitOfWorkFactory
from presentation_http import HttpPlaceOrderController


def build_factory() -> InMemoryUnitOfWorkFactory:
    """Create the unit of work factory and seed reference data."""
    factory = InMemoryUnitOfWorkFactory()

    factory.register_customer(CustomerId("cust-1"))
    factory.register_customer(CustomerId("cust-2"))

    factory.register_product(
        Product(sku=Sku("SKU-APPLE"), name="Apple"),
        Money(150),
    )
    factory.register_product(
        Product(sku=Sku("SKU-BREAD"), name="Bread"),
        Money(420),
    )
    factory.register_product(
        Product(sku=Sku("SKU-CHEESE"), name="Cheese"),
        Money(1250),
    )
    return factory


def build_service() -> PlaceOrderService:
    """Build the place-order service with its policies and unit of work."""
    return PlaceOrderService(
        unit_of_work_factory=build_factory(),
        pricing=PricingPolicy(),
        discount=PercentDiscountPolicy("SAVE10", 10),
    )


def build_handler() -> PlaceOrderHandler:
    """Build the application handler wrapping the place-order service."""
    return PlaceOrderHandler(build_service())


def build_controller() -> HttpPlaceOrderController:
    """Build the HTTP controller wrapping the application handler."""
    return HttpPlaceOrderController(build_handler())