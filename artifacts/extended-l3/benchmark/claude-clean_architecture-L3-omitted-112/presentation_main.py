"""Composition root wiring all layers together and demonstrating the feature."""
from domain_entity import Customer
from application_service import OrderService
from infrastructure_store import InMemoryDataStore
from infrastructure_repository import InMemoryOrderRepository, InMemoryCustomerRepository
from infrastructure_notification import ConsoleNotificationService, SequentialIdGenerator
from presentation_api import OrderApiController


def build_order_api_controller() -> OrderApiController:
    """Factory that assembles concrete infrastructure and wires the OrderService."""
    store = InMemoryDataStore()

    order_repository = InMemoryOrderRepository(store)
    customer_repository = InMemoryCustomerRepository(store)
    notification_service = ConsoleNotificationService()
    id_generator = SequentialIdGenerator()

    seed_customer = Customer(customer_id="cust-1", name="Ada Lovelace", email="ada@example.com")
    customer_repository.save(seed_customer)

    order_service = OrderService(
        order_repository=order_repository,
        customer_repository=customer_repository,
        notification_service=notification_service,
        id_generator=id_generator,
    )
    return OrderApiController(order_service)


def run_demo() -> None:
    """Runs a scripted walkthrough of the order placement feature."""
    controller = build_order_api_controller()

    place_result = controller.place_order(
        {
            "customer_id": "cust-1",
            "currency": "USD",
            "items": [
                {"product_id": "sku-1", "name": "Mechanical Keyboard", "unit_price": "89.99", "quantity": 1},
                {"product_id": "sku-2", "name": "USB Cable", "unit_price": "5.50", "quantity": 3},
            ],
        }
    )
    print("Place order result:", place_result)

    order_id = place_result["body"]["order_id"]

    fetch_result = controller.get_order(order_id)
    print("Fetch order result:", fetch_result)

    cancel_result = controller.cancel_order(order_id)
    print("Cancel order result:", cancel_result)

    missing_result = controller.get_order("does-not-exist")
    print("Missing order result:", missing_result)


if __name__ == "__main__":
    run_demo()