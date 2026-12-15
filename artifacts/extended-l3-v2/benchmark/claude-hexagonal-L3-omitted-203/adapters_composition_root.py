from core_order_service import OrderService
from core_validation import OrderValidator
from adapters_in_memory_repository import InMemoryOrderRepository
from adapters_payment_gateway import FakePaymentGatewayAdapter
from adapters_email_notifier import EmailNotifierAdapter
from adapters_rest_api import OrderController


def build_order_controller():
    """Factory function wiring adapters into ports and assembling the application service."""
    repository = InMemoryOrderRepository()
    payment_gateway = FakePaymentGatewayAdapter()
    notifier = EmailNotifierAdapter()
    validator = OrderValidator()
    service = OrderService(repository, payment_gateway, notifier, validator)
    return OrderController(service)


def run_demo():
    """Factory-style helper that exercises the wired application end to end."""
    controller = build_order_controller()
    response = controller.handle_place_order(
        {
            "customer_id": "CUST-1",
            "items": [
                {"product_id": "SKU-1", "unit_price": 25.0, "quantity": 2},
                {"product_id": "SKU-2", "unit_price": 10.0, "quantity": 1},
            ],
        }
    )
    print(response)
    order_id = response["body"].get("order_id")
    if order_id:
        print(controller.handle_get_order(order_id))


if __name__ == "__main__":
    run_demo()