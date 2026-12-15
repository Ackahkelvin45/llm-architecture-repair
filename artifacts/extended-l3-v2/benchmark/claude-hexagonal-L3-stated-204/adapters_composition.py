"""Composition root wiring adapters and core services into a runnable API."""

from adapters_repository import InMemoryOrderRepository
from adapters_payment import SimplePaymentGateway
from adapters_notification import ConsoleNotificationService
from core_service import OrderService
from adapters_api import OrderApi


def create_order_api() -> OrderApi:
    """Factory function that wires concrete adapters into the core service."""
    repository = InMemoryOrderRepository()
    payment_gateway = SimplePaymentGateway()
    notification_service = ConsoleNotificationService()
    service = OrderService(repository, payment_gateway, notification_service)
    return OrderApi(service)


if __name__ == "__main__":
    api = create_order_api()

    result = api.place_order(
        {
            "customer_id": "cust-1",
            "items": [
                {"product_id": "sku-1", "quantity": 2, "unit_price": 9.99},
                {"product_id": "sku-2", "quantity": 1, "unit_price": 19.5},
            ],
        }
    )
    print("Place order result:", result)

    if result.get("status") == "success":
        print("Fetch order:", api.get_order(result["order_id"]))

    print("All orders:", api.list_orders())