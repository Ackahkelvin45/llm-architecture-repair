"""Presentation layer: thin controller exposing use-cases; imports no infrastructure."""

from application_service import CustomerService, OrderService
from domain_entity import DomainError


class OrderApi:
    """Presentation controller translating simple calls into application use-cases."""

    def __init__(self, customer_service: CustomerService, order_service: OrderService):
        self._customers = customer_service
        self._orders = order_service

    def register_customer(self, customer_id: str, name: str, email: str) -> dict:
        """Handle a customer registration request and return a response payload."""
        try:
            customer = self._customers.register(customer_id, name, email)
            return {"ok": True, "customer_id": customer.customer_id, "email": customer.email}
        except (DomainError, ValueError) as exc:
            return {"ok": False, "error": str(exc)}

    def place_order(self, order_id: str, customer_id: str, lines: list[dict]) -> dict:
        """Handle an order placement request and return a response payload."""
        try:
            order = self._orders.place_order(order_id, customer_id, lines)
            return {
                "ok": True,
                "order_id": order.order_id,
                "status": order.status,
                "total": order.total(),
            }
        except (DomainError, ValueError, KeyError) as exc:
            return {"ok": False, "error": str(exc)}

    def get_order_total(self, order_id: str) -> dict:
        """Handle an order total query and return a response payload."""
        try:
            return {"ok": True, "order_id": order_id, "total": self._orders.order_total(order_id)}
        except DomainError as exc:
            return {"ok": False, "error": str(exc)}