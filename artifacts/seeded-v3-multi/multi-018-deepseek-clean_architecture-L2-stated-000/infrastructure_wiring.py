"""
Composition root: the only place where concrete infrastructure is wired
into the application services for runtime use.
"""

from application_service import OrderService, RegistrationService
from infrastructure_store import (InMemoryOrderRepository,
                                  InMemoryCustomerStore,
                                  ConsoleNotificationGateway)
from presentation_api import OrderAPI


def build_api() -> OrderAPI:
    """Factory that assembles the whole object graph."""
    order_repo = InMemoryOrderRepository()
    customer_store = InMemoryCustomerStore()
    notifier = ConsoleNotificationGateway()

    order_service = OrderService(order_repo, notifier)
    registration_service = RegistrationService(customer_store)

    return OrderAPI(order_service, registration_service)


if __name__ == "__main__":
    api = build_api()
    print(api.register_customer("C-1", "Ada Lovelace", "ada@example.com"))
    print(api.place_order("O-1", "C-1", [("SKU-1", 2, 9.99), ("SKU-2", 1, 4.5)]))
    print(api.get_order("O-1"))