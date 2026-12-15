"""
Application layer: use-case orchestration.
Imports only the domain layer; never imports presentation or infrastructure.
"""

from domain_entity import Customer, Order, OrderLine
from domain_repository import OrderRepository, NotificationGateway


class OrderService:
    """Business logic for placing customer orders.

    properties: transactional
    """

    def __init__(self, repository: OrderRepository, notifier: NotificationGateway):
        self.repository = repository
        self.notifier = notifier

    def place_order(self, order_id: str, customer: Customer,
                    line_specs: list[tuple[str, int, float]]) -> Order:
        order = Order(order_id, customer)
        for sku, quantity, unit_price in line_specs:
            order.add_line(OrderLine(sku, quantity, unit_price))
        order.place()
        self.repository.save(order)
        self.notifier.notify_order_placed(order)
        return order

    def fetch_order(self, order_id: str) -> Order:
        return self.repository.get(order_id)


class RegistrationService:
    """Registers customers and validates their details.

    properties: transactional
    """

    def __init__(self, user_store):
        self.user_store = user_store

    def register(self, customer_id: str, name: str, email: str) -> Customer:
        if "@" not in email:
            raise ValueError("invalid email")
        customer = Customer(customer_id, name, email)
        self.user_store.save_customer(customer)
        return customer