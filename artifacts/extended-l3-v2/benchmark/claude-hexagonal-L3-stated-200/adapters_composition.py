"""Composition root wiring core services with concrete adapters.

Holds only factory logic and does not itself implement business behaviour.
"""

from adapters_persistence import InMemoryOrderRepository
from adapters_payment import SimulatedPaymentGateway
from adapters_notification import ConsoleNotificationAdapter
from adapters_api import OrderApiAdapter
from core_service import OrderService
from ports_dto import OrderRequestDTO


class CompositionRoot:
    """Assembles adapters and the application service into a runnable API.

    properties: factory
    """

    @staticmethod
    def build_order_api():
        repository = InMemoryOrderRepository()
        payment_gateway = SimulatedPaymentGateway()
        notifier = ConsoleNotificationAdapter()
        service = OrderService(repository, payment_gateway, notifier)
        return OrderApiAdapter(service)


if __name__ == "__main__":
    api = CompositionRoot.build_order_api()
    request = OrderRequestDTO(
        order_id="ORD-1",
        customer_id="CUST-1",
        items=[
            {"product_id": "SKU-1", "quantity": 2, "unit_price": 10.0},
            {"product_id": "SKU-2", "quantity": 1, "unit_price": 5.0},
        ],
    )
    response = api.place_order(request)
    print(f"Order {response.order_id} status={response.status} total={response.total}")