from adapters_persistence import InMemoryOrderRepository
from adapters_notification import ConsoleNotificationAdapter
from adapters_api import OrderApiAdapter
from core_service import OrderService


def build_order_service():
    """Factory function wiring the OrderService with its concrete adapters."""
    repository = InMemoryOrderRepository()
    notifier = ConsoleNotificationAdapter()
    return OrderService(repository, notifier)


def build_api_adapter():
    """Factory function producing a ready-to-use API adapter."""
    service = build_order_service()
    return OrderApiAdapter(service)


def run_demo():
    """Runs a simple end-to-end demonstration of the wired hexagonal system."""
    api = build_api_adapter()
    request = {
        "customer_id": "cust-1",
        "items": [
            {"product_id": "sku-1", "quantity": 2, "unit_price": 9.99},
            {"product_id": "sku-2", "quantity": 1, "unit_price": 4.5},
        ],
    }
    response = api.handle_place_order_request(request)
    print(response)


if __name__ == "__main__":
    run_demo()