"""Composition root: wires infrastructure, application and presentation layers together."""
from domain_entity import Product
from domain_value_objects import Money
from infrastructure_repository import InMemoryProductRepository, InMemoryOrderRepository
from infrastructure_id_generator import SequentialIdGenerator
from application_service import OrderService
from presentation_api import OrderController


class ApplicationContext:
    """Builds and holds the fully wired object graph for the order placement feature."""

    def __init__(self):
        self.product_repository = InMemoryProductRepository()
        self.order_repository = InMemoryOrderRepository()
        self.id_generator = SequentialIdGenerator(prefix="ORD")
        self.order_service = OrderService(
            order_repository=self.order_repository,
            product_repository=self.product_repository,
            id_generator=self.id_generator,
        )
        self.controller = OrderController(self.order_service)

    def seed_catalog(self):
        """Populate the product catalog with sample data."""
        catalog = [
            Product("P1", "Wireless Mouse", Money(19.99), 10),
            Product("P2", "Mechanical Keyboard", Money(59.99), 5),
            Product("P3", "USB-C Hub", Money(24.50), 0),
        ]
        for product in catalog:
            self.product_repository.save(product)


def build_context():
    """Factory function that returns a ready-to-use ApplicationContext."""
    context = ApplicationContext()
    context.seed_catalog()
    return context


def main():
    context = build_context()
    controller = context.controller

    place_result = controller.handle_place_order({
        "customer_id": "CUST-1",
        "items": [
            {"product_id": "P1", "quantity": 2},
            {"product_id": "P2", "quantity": 1},
        ],
    })
    print("Place order:", place_result)

    if place_result["ok"]:
        order_id = place_result["data"]["order_id"]

        print("Get order:", controller.handle_get_order(order_id))

        pay_result = controller.handle_pay_order(order_id)
        print("Pay order:", pay_result)

        cancel_result = controller.handle_cancel_order(order_id)
        print("Cancel paid order (should fail):", cancel_result)

    out_of_stock_result = controller.handle_place_order({
        "customer_id": "CUST-2",
        "items": [{"product_id": "P3", "quantity": 1}],
    })
    print("Out of stock order:", out_of_stock_result)


if __name__ == "__main__":
    main()