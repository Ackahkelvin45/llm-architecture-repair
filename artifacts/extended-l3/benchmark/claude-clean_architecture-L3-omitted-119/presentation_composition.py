from infrastructure_repository import InMemoryOrderRepository
from infrastructure_payment import FakePaymentGateway
from infrastructure_notification import ConsoleNotificationService
from application_service import OrderService
from presentation_api import OrderController


class CompositionRoot:
    """Composition root responsible for wiring together concrete implementations of each layer."""

    @staticmethod
    def build_order_controller() -> OrderController:
        repository = InMemoryOrderRepository()
        payment_gateway = FakePaymentGateway(decline_above=5000.0)
        notification_service = ConsoleNotificationService()
        service = OrderService(repository, payment_gateway, notification_service)
        return OrderController(service)


def main():
    controller = CompositionRoot.build_order_controller()

    payload = {
        "customer_id": "cust-1",
        "street": "123 Main St",
        "city": "Springfield",
        "postal_code": "00000",
        "country": "USA",
        "items": [
            {"product_id": "p1", "name": "Widget", "unit_price": 19.99, "quantity": 3},
            {"product_id": "p2", "name": "Gadget", "unit_price": 49.99, "quantity": 1},
        ],
        "currency": "USD",
    }

    place_result = controller.handle_place_order(payload)
    print("Place order result:", place_result)

    if place_result["status"] == 201:
        order_id = place_result["body"]["order_id"]
        get_result = controller.handle_get_order(order_id)
        print("Get order result:", get_result)

        cancel_result = controller.handle_cancel_order(order_id)
        print("Cancel order result:", cancel_result)


if __name__ == "__main__":
    main()