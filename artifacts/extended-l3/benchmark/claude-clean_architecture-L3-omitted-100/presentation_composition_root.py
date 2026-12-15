from application_service import OrderService
from infrastructure_repository import InMemoryOrderRepository
from infrastructure_inventory import InMemoryInventoryService
from infrastructure_notification import ConsoleNotificationService
from infrastructure_idgen import SequentialIdGenerator
from presentation_api import OrderApiController


def build_order_controller(initial_stock=None):
    """Factory function that wires concrete infrastructure implementations and returns a ready controller."""
    repository = InMemoryOrderRepository()
    inventory = InMemoryInventoryService(initial_stock or {"WIDGET": 100, "GADGET": 50})
    notifier = ConsoleNotificationService()
    id_generator = SequentialIdGenerator(seed=1000)
    service = OrderService(repository, inventory, notifier, id_generator)
    controller = OrderApiController(service)
    return controller


def main():
    controller = build_order_controller()

    place_result = controller.handle_place_order(
        {
            "customer_id": "cust-1",
            "customer_name": "Alice",
            "customer_email": "alice@example.com",
            "items": [
                {"product_id": "WIDGET", "quantity": 2, "unit_price": 9.99},
                {"product_id": "GADGET", "quantity": 1, "unit_price": 19.99},
            ],
        }
    )
    print("Place order result:", place_result)

    order_id = place_result["body"].get("order_id")
    if order_id is not None:
        get_result = controller.handle_get_order(order_id)
        print("Get order result:", get_result)

        cancel_result = controller.handle_cancel_order(order_id)
        print("Cancel order result:", cancel_result)


if __name__ == "__main__":
    main()