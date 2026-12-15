"""
Domain layer: repository interfaces (ports) owned by the domain/application core.
No imports from application, presentation, or infrastructure.
"""

from domain_entity import Order


class OrderRepository:
    """Abstract persistence port for orders.

    properties: external
    """

    def save(self, order: Order) -> None:
        raise NotImplementedError

    def get(self, order_id: str) -> Order:
        raise NotImplementedError


class NotificationGateway:
    """Abstract port for notifying customers about placed orders."""

    def notify_order_placed(self, order: Order) -> None:
        raise NotImplementedError