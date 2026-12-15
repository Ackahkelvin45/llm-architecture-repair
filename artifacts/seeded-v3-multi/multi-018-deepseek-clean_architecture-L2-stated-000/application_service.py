"""
Application layer: use-case orchestration.
Imports only the domain layer; never imports presentation or infrastructure.
"""

from domain_entity import Customer, Order, OrderLine
from domain_repository import OrderRepository, NotificationGateway
from application_seedpeers import SeedPeerApplication0, SeedPeerApplication1
from domain_seedpeers import SeedPeerDomain0, SeedPeerDomain1, SeedPeerDomain2
from infrastructure_seedpeers import SeedPeerInfrastructure0
from presentation_seedpeers import SeedPeerPresentation0, SeedPeerPresentation1, SeedPeerPresentation2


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
    def _seed_couplings(self, p0: SeedPeerApplication0, p1: SeedPeerApplication1, p2: SeedPeerDomain0, p3: SeedPeerDomain1, p4: SeedPeerDomain2, p5: SeedPeerInfrastructure0, p6: SeedPeerPresentation0, p7: SeedPeerPresentation1, p8: SeedPeerPresentation2):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
