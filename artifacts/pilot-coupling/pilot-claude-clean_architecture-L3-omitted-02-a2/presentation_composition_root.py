from application_service import OrderService
from infrastructure_repository import InMemoryOrderRepository, InMemoryCustomerRepository
from infrastructure_id_generator import SequentialIdGenerator
from infrastructure_notification import ConsoleNotificationGateway
from presentation_api import OrderController


def build_order_controller() -> OrderController:
    """Factory function wiring together all architectural layers into a usable OrderController."""
    order_repository = InMemoryOrderRepository()
    customer_repository = InMemoryCustomerRepository()
    id_generator = SequentialIdGenerator()
    notification_gateway = ConsoleNotificationGateway()

    order_service = OrderService(
        order_repository, customer_repository, id_generator, notification_gateway
    )
    return OrderController(order_service)


def run_demo():
    """Demonstrates placing, retrieving, and cancelling an order end to end."""
    controller = build_order_controller()

    place_result = controller.place_order(
        {
            "customer_id": "cust-1",
            "items": [
                {"product_id": "widget", "quantity": 2, "unit_price_amount": 9.99},
                {"product_id": "gadget", "quantity": 1, "unit_price_amount": 19.99},
            ],
        }
    )
    print("Place order result:", place_result)

    order_id = place_result["body"]["order_id"]
    print("Get order result:", controller.get_order(order_id))
    print("Cancel order result:", controller.cancel_order(order_id))


if __name__ == "__main__":
    run_demo()