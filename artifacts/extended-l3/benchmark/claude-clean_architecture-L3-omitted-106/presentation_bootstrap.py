from domain_entity import Customer, Product
from domain_value_objects import Money
from infrastructure_repository import (
    InMemoryOrderRepository,
    InMemoryCustomerRepository,
    InMemoryProductRepository,
)
from infrastructure_payment import SimulatedPaymentGateway
from infrastructure_notification import ConsoleNotificationService
from application_service import OrderService
from presentation_api import OrderController


class ApplicationBootstrap:
    """Composition root wiring together infrastructure, application and presentation layers."""

    def __init__(self):
        self.order_repository = InMemoryOrderRepository()
        self.customer_repository = InMemoryCustomerRepository()
        self.product_repository = InMemoryProductRepository()
        self.payment_gateway = SimulatedPaymentGateway()
        self.notification_service = ConsoleNotificationService()

        self.order_service = OrderService(
            self.order_repository,
            self.customer_repository,
            self.product_repository,
            self.payment_gateway,
            self.notification_service,
        )
        self.controller = OrderController(self.order_service)

    def seed_demo_data(self):
        customer = Customer("CUST-1", "Alice", "alice@example.com")
        self.customer_repository.add(customer)

        laptop = Product("PROD-1", "Laptop", Money(1200.0), stock=5)
        mouse = Product("PROD-2", "Mouse", Money(25.0), stock=10)
        self.product_repository.save(laptop)
        self.product_repository.save(mouse)


def build_application():
    """Factory function assembling a fully wired ApplicationBootstrap with demo data."""
    app = ApplicationBootstrap()
    app.seed_demo_data()
    return app


if __name__ == "__main__":
    app = build_application()

    result = app.controller.place_order(
        {
            "customer_id": "CUST-1",
            "items": [
                {"product_id": "PROD-1", "quantity": 1},
                {"product_id": "PROD-2", "quantity": 2},
            ],
        }
    )
    print(result)

    if result["status_code"] == 201:
        status_result = app.controller.get_order_status(result["body"]["order_id"])
        print(status_result)

    bad_result = app.controller.place_order(
        {
            "customer_id": "CUST-1",
            "items": [{"product_id": "PROD-1", "quantity": 100}],
        }
    )
    print(bad_result)