"""Composition root: wires infrastructure adapters into application services and presentation."""

from application_service import CustomerService, OrderService
from infrastructure_store import InMemoryCustomerRepository, InMemoryOrderRepository
from presentation_api import OrderApi


def build_application() -> OrderApi:
    """Construct the full dependency graph and return the presentation API."""
    customer_repo = InMemoryCustomerRepository()
    order_repo = InMemoryOrderRepository()
    customer_service = CustomerService(customer_repo)
    order_service = OrderService(customer_repo, order_repo)
    return OrderApi(customer_service, order_service)


def demo() -> None:
    """Run a small end-to-end demonstration of the wired application."""
    api = build_application()
    print(api.register_customer("c1", "Ada Lovelace", "ada@example.com"))
    print(api.register_customer("c1", "Duplicate", "dup@example.com"))
    print(
        api.place_order(
            "o1",
            "c1",
            [
                {"product_id": "p1", "unit_price": 500, "quantity": 2},
                {"product_id": "p2", "unit_price": 250, "quantity": 1},
            ],
        )
    )
    print(api.get_order_total("o1"))
    print(api.place_order("o2", "missing", []))


if __name__ == "__main__":
    demo()