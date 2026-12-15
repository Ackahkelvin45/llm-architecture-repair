from domain_entity import Product
from domain_value_objects import Money
from infrastructure_repository import InMemoryOrderRepository, InMemoryProductRepository
from application_service import OrderService
from presentation_api import OrderAPI


class CompositionRoot:
    """Wiring class that assembles concrete implementations into a ready-to-use API."""

    @staticmethod
    def build_order_api() -> OrderAPI:
        product_repository = InMemoryProductRepository()
        order_repository = InMemoryOrderRepository()

        seed_products = [
            Product(product_id="P1", name="Widget", price=Money("9.99"), stock_quantity=100),
            Product(product_id="P2", name="Gadget", price=Money("19.99"), stock_quantity=50),
        ]
        for product in seed_products:
            product_repository.save(product)

        order_service = OrderService(
            order_repository=order_repository,
            product_repository=product_repository,
        )
        return OrderAPI(order_service=order_service)


if __name__ == "__main__":
    api = CompositionRoot.build_order_api()

    place_result = api.place_order(
        {
            "customer_id": "C1",
            "items": [{"product_id": "P1", "quantity": 2}],
        }
    )
    print("Place order:", place_result)

    order_id = place_result["body"]["order_id"]
    print("Get order:", api.get_order(order_id))
    print("Cancel order:", api.cancel_order(order_id))