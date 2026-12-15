"""
Application layer: use-case orchestration.
Depends only on domain and the abstract ports (application_layer).
No imports from presentation or infrastructure.
"""

from application_port import OrderRepository, PaymentGateway
from domain_entity import Order, DomainError


class OrderService:
    """
    Business logic for placing customer orders.
    properties: transactional
    """

    def __init__(self, repository: OrderRepository, gateway: PaymentGateway):
        self._repository = repository
        self._gateway = gateway

    def place_order(self, order_id: str, customer_id: str, total_cents: int) -> Order:
        """Create, charge for, and persist a new order."""
        if not self._gateway.charge(customer_id, total_cents):
            raise DomainError(f"Payment failed for customer {customer_id}")

        order = Order(order_id, customer_id, total_cents)
        order.confirm()
        self._repository.save(order)
        return order

    def get_order(self, order_id: str) -> Order | None:
        """Retrieve an existing order."""
        return self._repository.get(order_id)