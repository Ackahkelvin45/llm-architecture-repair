from domain_entity import Product
from domain_value_objects import Money
from infrastructure_repository import InMemoryProductRepository, InMemoryOrderRepository
from infrastructure_notification import ConsoleNotificationService
from application_service import OrderService
from presentation_api import OrderController


class ApplicationBootstrap:
    """Composition root responsible for wiring dependencies and seeding demo data."""

    def __init__(self):
        self.product_repository = InMemoryProductRepository()
        self.order_repository = InMemoryOrderRepository()
        self.notification_service = ConsoleNotificationService()
        self.order_service = OrderService(
            self.product_repository, self.order_repository, self.notification_service
        )
        self.order_controller = OrderController(self.order_service)
        self._seed_products()

    def _seed_products(self):
        self.product_repository.add(Product("P1", "Wireless Mouse", Money(25.99), 10))
        self.product_repository.add(Product("P2", "Mechanical Keyboard", Money(89.50), 5))

    def get_controller(self):
        return self.order_controller


def main():
    bootstrap = ApplicationBootstrap()
    controller = bootstrap.get_controller()

    payload = {
        "customer_id": "C100",
        "items": [
            {"product_id": "P1", "quantity": 2},
            {"product_id": "P2", "quantity": 1},
        ],
    }
    result = controller.handle_place_order(payload)
    print("Place order result:", result)

    if result["status"] == 201:
        order_id = result["body"]["order_id"]
        fetched = controller.handle_get_order(order_id)
        print("Fetch order result:", fetched)

    bad_payload = {
        "customer_id": "C101",
        "items": [{"product_id": "P1", "quantity": 999}],
    }
    bad_result = controller.handle_place_order(bad_payload)
    print("Bad order result:", bad_result)


if __name__ == "__main__":
    main()