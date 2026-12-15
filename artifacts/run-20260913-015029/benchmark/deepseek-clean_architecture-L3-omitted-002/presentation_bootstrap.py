"""Composition root wiring infrastructure, application and presentation layers."""

from presentation_api import OrderApiController, OrderApiRouter
from application_service import OrderPlacementService
from domain_order import PricingPolicy
from infrastructure_store import InMemoryOrderRepository
from infrastructure_gateway import SimulatedPaymentGateway


def build_repository() -> InMemoryOrderRepository:
    """Create the order repository used by the running application."""
    return InMemoryOrderRepository()


def build_gateway() -> SimulatedPaymentGateway:
    """Create the payment gateway used by the running application."""
    return SimulatedPaymentGateway(credit_limit=1000.0)


def build_service() -> OrderPlacementService:
    """Assemble the application service with its collaborators."""
    return OrderPlacementService(
        repository=build_repository(),
        gateway=build_gateway(),
        pricing=PricingPolicy(),
    )


def build_router() -> OrderApiRouter:
    """Assemble the presentation router wired to the application service."""
    controller = OrderApiController(build_service())
    return OrderApiRouter(controller)


def main() -> None:
    """Run a small demonstration of the assembled backend feature."""
    router = build_router()
    print(router.dispatch("POST /orders", {
        "customer_id": "CUST-1",
        "sku": "WIDGET",
        "quantity": 12,
        "unit_price": 25.0,
    }))
    print(router.dispatch("POST /orders", {
        "customer_id": "CUST-2",
        "sku": "GADGET",
        "quantity": 1,
        "unit_price": 2000.0,
    }))
    print(router.dispatch("GET /orders", {}))


if __name__ == "__main__":
    main()