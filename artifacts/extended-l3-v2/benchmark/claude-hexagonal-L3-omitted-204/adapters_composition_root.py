"""Composition root wiring adapters into ports to build a runnable OrderApi."""

from core_services import OrderService
from adapters_memory_repository import InMemoryOrderRepository
from adapters_email_notification import ConsoleEmailNotifier
from adapters_payment_gateway import FakePaymentGateway
from adapters_rest_api import OrderApi


def build_order_api(always_approve_payments: bool = True) -> OrderApi:
    """Factory function assembling all adapters and returning the driving API."""
    repository = InMemoryOrderRepository()
    notifier = ConsoleEmailNotifier()
    payment = FakePaymentGateway(always_approve=always_approve_payments)
    service = OrderService(repository=repository, notifier=notifier, payment=payment)
    return OrderApi(service)


if __name__ == "__main__":
    api = build_order_api()

    create_response = api.post_order({
        "customer_id": "cust-1",
        "items": [
            {"product_id": "sku-1", "quantity": 2, "unit_price": 9.99},
            {"product_id": "sku-2", "quantity": 1, "unit_price": 25.00},
        ],
    })
    print("create:", create_response)

    order_id = create_response["body"]["id"]
    print("fetch:", api.get_order(order_id))
    print("cancel:", api.delete_order(order_id))
    print("fetch-after-cancel:", api.get_order(order_id))