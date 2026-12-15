"""
Infrastructure layer: concrete adapters implementing domain ports.
Imports the domain layer only; never imports presentation.
"""

from domain_entity import Customer, Order
from domain_repository import OrderRepository, NotificationGateway


class InMemoryOrderRepository(OrderRepository):
    """In-memory persistence adapter for orders."""

    def __init__(self):
        self._orders: dict[str, Order] = {}

    def save(self, order: Order) -> None:
        self._orders[order.order_id] = order

    def get(self, order_id: str) -> Order:
        if order_id not in self._orders:
            raise KeyError(f"order {order_id} not found")
        return self._orders[order_id]


class InMemoryCustomerStore:
    """In-memory persistence adapter for customers."""

    def __init__(self):
        self._customers: dict[str, Customer] = {}

    def save_customer(self, customer: Customer) -> None:
        self._customers[customer.customer_id] = customer

    def get_customer(self, customer_id: str) -> Customer:
        return self._customers[customer_id]


class ConsoleNotificationGateway(NotificationGateway):
    """Notification adapter that writes messages to the console."""

    def notify_order_placed(self, order: Order) -> None:
        print(f"[notify] order {order.order_id} placed for "
              f"{order.customer.name} total={order.total()}")