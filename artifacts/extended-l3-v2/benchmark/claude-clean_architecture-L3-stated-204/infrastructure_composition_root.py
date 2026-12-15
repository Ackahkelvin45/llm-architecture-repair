"""Composition root module wiring concrete infrastructure implementations
into application services and presentation controllers."""

from infrastructure_repository import InMemoryOrderRepository
from infrastructure_unit_of_work import InMemoryUnitOfWork
from infrastructure_payment_gateway import ExternalPaymentGateway
from domain_services import PricingService, OrderValidationService
from application_service import OrderPlacementService
from presentation_api import OrderController


class CompositionRoot:
    """Wiring module assembling concrete implementations for the order
    placement feature and producing a ready-to-use presentation controller."""

    @staticmethod
    def build_order_controller() -> OrderController:
        repository = InMemoryOrderRepository()
        unit_of_work = InMemoryUnitOfWork(repository)
        payment_gateway = ExternalPaymentGateway()
        pricing_service = PricingService()
        validation_service = OrderValidationService()

        order_service = OrderPlacementService(
            unit_of_work, payment_gateway, pricing_service, validation_service
        )
        return OrderController(order_service)


if __name__ == "__main__":
    controller = CompositionRoot.build_order_controller()
    result = controller.handle_place_order(
        {
            "customer_id": "CUST-1",
            "items": [("SKU-1", 2, 10.0), ("SKU-2", 1, 5.0)],
            "currency": "USD",
        }
    )
    print(result)