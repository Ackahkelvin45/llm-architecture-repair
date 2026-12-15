"""Composition root wiring together all layers of the application."""

from application_service import OrderService
from infrastructure_repository import InMemoryOrderRepository, InMemoryCustomerRepository
from infrastructure_payment import FakePaymentGateway, SequentialOrderIdGenerator
from presentation_api import OrderController


def build_order_controller() -> OrderController:
    """Factory function assembling concrete dependencies into an OrderController."""
    order_repo = InMemoryOrderRepository()
    customer_repo = InMemoryCustomerRepository()
    payment_gateway = FakePaymentGateway(decline_above=5000.0)
    id_generator = SequentialOrderIdGenerator()

    service = OrderService(order_repo, customer_repo, payment_gateway, id_generator)
    return OrderController(service)


def run_demo() -> None:
    """Run a small demonstration of the order placement workflow."""
    controller = build_order_controller()

    result = controller.place_order({
        "customer_id": "cust-1",
        "currency": "USD",
        "items": [
            {"product_id": "sku-1", "quantity": 2, "unit_price": 19.99},
            {"product_id": "sku-2", "quantity": 1, "unit_price": 49.50},
        ],
    })
    print("Place order:", result)

    if result.get("status") == "ok":
        order_id = result["order_id"]
        print("Status:", controller.get_status(order_id))
        print("Cancel:", controller.cancel_order(order_id))

    failure = controller.place_order({"customer_id": "unknown", "items": []})
    print("Expected failure:", failure)


if __name__ == "__main__":
    run_demo()