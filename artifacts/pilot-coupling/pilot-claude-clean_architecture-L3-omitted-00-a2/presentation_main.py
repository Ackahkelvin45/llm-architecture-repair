from domain_entities import Customer
from infrastructure_repository import InMemoryOrderRepository, InMemoryCustomerRepository
from infrastructure_id_generator import SequentialIdGenerator
from infrastructure_notification import ConsoleNotificationService
from application_service import OrderService
from presentation_api import OrderController


def build_order_controller() -> OrderController:
    """Composition root factory wiring infrastructure, application and presentation layers together."""
    order_repo = InMemoryOrderRepository()
    customer_repo = InMemoryCustomerRepository()
    id_generator = SequentialIdGenerator()
    notifier = ConsoleNotificationService()

    customer_repo.save(Customer("cust-1", "Ada Lovelace", "ada@example.com"))

    order_service = OrderService(order_repo, customer_repo, id_generator, notifier)
    return OrderController(order_service)


def main():
    controller = build_order_controller()

    place_payload = {
        "customer_id": "cust-1",
        "currency": "USD",
        "items": [
            {"product_id": "p1", "name": "Widget", "unit_price": 9.99, "quantity": 3, "currency": "USD"},
            {"product_id": "p2", "name": "Gadget", "unit_price": 19.99, "quantity": 1, "currency": "USD"},
        ],
    }
    result = controller.handle_place_order(place_payload)
    print("Place order result:", result)

    if result["status"] == "ok":
        order_id = result["data"]["order_id"]
        print("Get order result:", controller.handle_get_order(order_id))
        print("Cancel order result:", controller.handle_cancel_order(order_id))

    print(
        "Unknown customer result:",
        controller.handle_place_order({"customer_id": "nope", "items": []}),
    )


if __name__ == "__main__":
    main()