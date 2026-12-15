from domain_entity import Product
from domain_value_objects import Money
from domain_services import PricingService
from infrastructure_repository import InMemoryOrderRepository, InMemoryProductRepository
from infrastructure_payment_gateway import FakePaymentGateway
from infrastructure_notification import ConsoleNotificationService
from application_service import OrderService
from presentation_api import OrderController


class CompositionRoot:
    """Factory class that wires concrete infrastructure adapters into the application layer."""

    @staticmethod
    def build_controller() -> OrderController:
        product_repo = InMemoryProductRepository()
        product_repo.add_product(Product("P1", "Widget", Money(9.99)))
        product_repo.add_product(Product("P2", "Gadget", Money(19.99)))

        order_repo = InMemoryOrderRepository()
        payment_gateway = FakePaymentGateway(decline_over_amount=5000.0)
        notifier = ConsoleNotificationService()
        pricing_service = PricingService()

        order_service = OrderService(
            order_repo=order_repo,
            product_repo=product_repo,
            payment_gateway=payment_gateway,
            notifier=notifier,
            pricing_service=pricing_service,
        )
        return OrderController(order_service)


def run_demo() -> None:
    controller = CompositionRoot.build_controller()

    result = controller.handle_place_order(
        {
            "order_id": "ORD-1",
            "customer_id": "CUST-1",
            "customer_name": "Alice",
            "customer_email": "alice@example.com",
            "items": [
                {"product_id": "P1", "quantity": 2},
                {"product_id": "P2", "quantity": 6},
            ],
        }
    )
    print(result)

    status = controller.handle_get_order_status("ORD-1")
    print(status)

    missing_product_result = controller.handle_place_order(
        {
            "order_id": "ORD-2",
            "customer_id": "CUST-2",
            "customer_name": "Bob",
            "customer_email": "bob@example.com",
            "items": [{"product_id": "UNKNOWN", "quantity": 1}],
        }
    )
    print(missing_product_result)


if __name__ == "__main__":
    run_demo()