from domain_entities import Money
from domain_services import PricingService
from infrastructure_repository import InMemoryOrderRepository
from infrastructure_payment_gateway import ExternalPaymentGateway
from infrastructure_notifier import EmailNotifier
from application_service import OrderPlacementService
from presentation_api import OrderController


def build_order_controller() -> OrderController:
    """Factory function wiring concrete adapters into the use case service."""
    repository = InMemoryOrderRepository()
    gateway = ExternalPaymentGateway()
    notifier = EmailNotifier()
    pricing_service = PricingService()
    service = OrderPlacementService(repository, gateway, pricing_service, notifier)
    return OrderController(service)


if __name__ == "__main__":
    controller = build_order_controller()
    response = controller.handle_place_order({
        "customer_id": "cust-1",
        "items": [
            {"product_id": "sku-1", "quantity": 2, "unit_price": Money(10)},
        ],
    })
    print(response)