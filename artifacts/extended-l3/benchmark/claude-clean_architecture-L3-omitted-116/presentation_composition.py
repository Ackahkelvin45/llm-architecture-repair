from domain_entity import Product, Customer
from domain_value_objects import Money, Address
from infrastructure_store import InMemoryDataStore
from infrastructure_repository import (
    InMemoryOrderRepository,
    InMemoryProductRepository,
    InMemoryCustomerRepository,
)
from infrastructure_gateway import SimplePaymentGateway, ConsoleNotificationService
from application_service import OrderService
from presentation_api import OrderController


class CompositionRoot:
    """Factory responsible for wiring together all architectural layers."""

    @staticmethod
    def build_controller():
        store = InMemoryDataStore()
        store.customers["cust-1"] = Customer(
            "cust-1", "Alice", Address("1 Main St", "Springfield", "12345", "USA")
        )
        store.products["prod-1"] = Product("prod-1", "Widget", Money(9.99), 100)
        store.products["prod-2"] = Product("prod-2", "Gadget", Money(19.99), 50)

        order_repo = InMemoryOrderRepository(store)
        product_repo = InMemoryProductRepository(store)
        customer_repo = InMemoryCustomerRepository(store)
        payment_gateway = SimplePaymentGateway()
        notification_service = ConsoleNotificationService()

        order_service = OrderService(
            order_repo, product_repo, customer_repo, payment_gateway, notification_service
        )
        return OrderController(order_service)


def main():
    controller = CompositionRoot.build_controller()

    result = controller.place_order(
        {
            "customer_id": "cust-1",
            "items": [
                {"product_id": "prod-1", "quantity": 2},
                {"product_id": "prod-2", "quantity": 1},
            ],
        }
    )
    print(result)

    if result["status"] == "success":
        order_id = result["data"]["order_id"]
        fetched = controller.get_order(order_id)
        print(fetched)


if __name__ == "__main__":
    main()