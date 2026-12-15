from domain_entity import Customer
from infrastructure_repository import InMemoryOrderRepository, InMemoryCustomerRepository
from infrastructure_payment import SimplePaymentGateway
from infrastructure_notification import ConsoleNotificationService
from application_service import OrderService
from presentation_api import OrderController


class CompositionRoot:
    """Wires together concrete implementations and exposes a ready-to-use controller."""

    @staticmethod
    def build_order_controller() -> OrderController:
        order_repo = InMemoryOrderRepository()
        customer_repo = InMemoryCustomerRepository()
        payment_gateway = SimplePaymentGateway()
        notifier = ConsoleNotificationService()

        customer_repo.save(Customer(customer_id="cust-1", name="Alice", email="alice@example.com"))

        service = OrderService(order_repo, customer_repo, payment_gateway, notifier)
        return OrderController(service)


def main():
    controller = CompositionRoot.build_order_controller()
    place_payload = {
        "customer_id": "cust-1",
        "items": [
            {"product_id": "sku-1", "quantity": 2, "unit_price": 9.99, "currency": "USD"},
            {"product_id": "sku-2", "quantity": 1, "unit_price": 19.99, "currency": "USD"},
        ],
    }
    result = controller.handle_place_order(place_payload)
    print(result)
    if result["status"] == "ok":
        order_id = result["order"]["order_id"]
        print(controller.handle_get_order(order_id))
        print(controller.handle_cancel_order(order_id))


if __name__ == "__main__":
    main()