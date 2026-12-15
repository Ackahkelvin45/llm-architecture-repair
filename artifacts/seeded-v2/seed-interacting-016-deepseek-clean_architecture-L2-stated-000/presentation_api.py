"""
Presentation layer: thin adapters that wire up dependencies and expose use cases.
Imports application and domain; never imports infrastructure directly.
"""

from domain_entity import Customer
from application_service import OrderService, RegistrationService


class OrderAPI:
    """Thin presentation facade exposing order operations."""

    def __init__(self, order_service: OrderService,
                 registration_service: RegistrationService):
        self.order_service = order_service
        self.registration_service = registration_service

    def register_customer(self, customer_id: str, name: str, email: str) -> dict:
        customer = self.registration_service.register(customer_id, name, email)
        return {"customer_id": customer.customer_id, "name": customer.name}

    def place_order(self, order_id: str, customer_id: str,
                    line_specs: list[tuple[str, int, float]]) -> dict:
        customer: Customer = self.registration_service.user_store.get_customer(customer_id)
        order = self.order_service.place_order(order_id, customer, line_specs)
        return {"order_id": order.order_id, "total": order.total(),
                "placed": order.is_placed}

    def get_order(self, order_id: str) -> dict:
        order = self.order_service.fetch_order(order_id)
        return {"order_id": order.order_id, "total": order.total(),
                "placed": order.is_placed}