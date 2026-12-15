from application_service import OrderService
from infrastructure_repository import InMemoryOrderRepository, InMemoryProductRepository
from infrastructure_id_generator import SequentialIdGenerator
from infrastructure_notifier import ConsoleNotificationService
from presentation_api import OrderApiController
from domain_value_objects import Money


def build_default_catalog():
    """Factory function producing a sample product catalog for demo purposes."""
    return {
        "SKU-1": (10, Money(19.99)),
        "SKU-2": (5, Money(49.50)),
    }


def build_order_service() -> OrderService:
    """Factory function wiring infrastructure adapters into an OrderService."""
    order_repo = InMemoryOrderRepository()
    product_repo = InMemoryProductRepository(build_default_catalog())
    id_gen = SequentialIdGenerator()
    notifier = ConsoleNotificationService()
    return OrderService(order_repo, product_repo, id_gen, notifier)


def build_api_controller() -> OrderApiController:
    """Factory function producing a fully wired OrderApiController (composition root)."""
    return OrderApiController(build_order_service())


def main():
    controller = build_api_controller()

    place_result = controller.place_order(
        {
            "customer_id": "CUST-1",
            "items": [
                {"product_id": "SKU-1", "quantity": 2},
                {"product_id": "SKU-2", "quantity": 1},
            ],
        }
    )
    print(place_result)

    order_id = place_result["body"]["order_id"]
    print(controller.get_order(order_id))
    print(controller.cancel_order(order_id))


if __name__ == "__main__":
    main()