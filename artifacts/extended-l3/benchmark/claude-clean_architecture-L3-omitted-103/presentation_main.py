"""Composition root wiring the layered application together and a demo entry point."""
from domain_entity import Product
from domain_value_objects import Money
from application_service import OrderService
from infrastructure_repository import InMemoryOrderRepository, InMemoryProductRepository
from infrastructure_payment import FakePaymentGateway
from infrastructure_notification import ConsoleNotificationService
from presentation_api import OrderApiController


class CompositionRoot:
    """Wires together concrete infrastructure implementations behind application ports."""

    def __init__(self):
        self.product_repository = InMemoryProductRepository()
        self.order_repository = InMemoryOrderRepository()
        self.payment_gateway = FakePaymentGateway()
        self.notification_service = ConsoleNotificationService()
        self.order_service = OrderService(
            order_repository=self.order_repository,
            product_repository=self.product_repository,
            payment_gateway=self.payment_gateway,
            notification_service=self.notification_service,
        )
        self.api_controller = OrderApiController(self.order_service)

    def seed_demo_data(self):
        self.product_repository.seed(Product("p1", "Wireless Mouse", Money(25.99), 10))
        self.product_repository.seed(Product("p2", "Mechanical Keyboard", Money(89.50), 5))


def build_application() -> CompositionRoot:
    """Factory function assembling a fully wired CompositionRoot instance."""
    root = CompositionRoot()
    root.seed_demo_data()
    return root


if __name__ == "__main__":
    app = build_application()

    place_order_payload = {
        "customer_id": "cust-1",
        "items": [
            {"product_id": "p1", "quantity": 2},
            {"product_id": "p2", "quantity": 1},
        ],
        "street": "123 Main St",
        "city": "Springfield",
        "zip_code": "12345",
        "country": "USA",
    }

    result = app.api_controller.handle_place_order(place_order_payload)
    print(result)

    if result["status_code"] == 201:
        order_id = result["body"]["order_id"]
        fetch_result = app.api_controller.handle_get_order(order_id)
        print(fetch_result)