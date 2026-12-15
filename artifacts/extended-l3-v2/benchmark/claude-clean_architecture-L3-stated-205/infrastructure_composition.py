from infrastructure_store import InMemoryOrderRepository
from infrastructure_payment_gateway import SimulatedExternalPaymentGateway
from application_service import OrderService
from presentation_api import OrderApiController
from presentation_serializer import OrderResultSerializer


def build_order_api_controller():
    """Factory function wiring infrastructure, application and presentation layers together."""
    repository = InMemoryOrderRepository()
    gateway = SimulatedExternalPaymentGateway()
    service = OrderService(repository, gateway)
    serializer = OrderResultSerializer()
    return OrderApiController(service, serializer)


if __name__ == "__main__":
    controller = build_order_api_controller()
    sample_payload = {
        "customer_id": "CUST-1",
        "items": [
            ("SKU-1", 2, 100, "USD"),
            ("SKU-2", 1, 50, "USD"),
        ],
    }
    response = controller.handle_place_order(sample_payload)
    print(response)