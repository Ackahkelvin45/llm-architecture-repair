from domain_entity import Product
from domain_value_objects import Money
from infrastructure_store import InMemoryDataStore
from infrastructure_repository import InMemoryOrderRepository, InMemoryProductRepository
from infrastructure_gateway import SequentialIdGenerator, ConsoleNotificationGateway
from application_service import OrderService
from presentation_api import OrderController


class ApplicationFactory:
    """Composition root responsible for wiring together all architectural layers."""

    @staticmethod
    def create_controller() -> OrderController:
        store = InMemoryDataStore()
        order_repo = InMemoryOrderRepository(store)
        product_repo = InMemoryProductRepository(store)
        id_generator = SequentialIdGenerator()
        notifier = ConsoleNotificationGateway()

        product_repo.save(Product("P1", "Widget", Money(9.99), stock=10))
        product_repo.save(Product("P2", "Gadget", Money(19.99), stock=5))

        service = OrderService(order_repo, product_repo, id_generator, notifier)
        return OrderController(service)


def run_demo():
    controller = ApplicationFactory.create_controller()

    place_result = controller.handle_place_order({
        "customer_id": "CUST-1",
        "items": [
            {"product_id": "P1", "quantity": 2},
            {"product_id": "P2", "quantity": 1},
        ],
    })
    print("Place order result:", place_result)

    if place_result["status"] == "ok":
        order_id = place_result["data"]["order_id"]

        get_result = controller.handle_get_order(order_id)
        print("Get order result:", get_result)

        cancel_result = controller.handle_cancel_order(order_id)
        print("Cancel order result:", cancel_result)

    bad_result = controller.handle_place_order({
        "customer_id": "CUST-2",
        "items": [{"product_id": "P2", "quantity": 999}],
    })
    print("Insufficient stock result:", bad_result)


if __name__ == "__main__":
    run_demo()