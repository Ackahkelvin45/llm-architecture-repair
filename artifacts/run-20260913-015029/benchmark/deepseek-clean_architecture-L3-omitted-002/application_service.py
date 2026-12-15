"""Application layer orchestrating order placement business rules."""

from dataclasses import dataclass, field
from typing import List

from domain_order import Order, OrderStatus, PricingPolicy
from infrastructure_store import OrderRepository
from infrastructure_gateway import PaymentGateway


@dataclass
class OrderRequest:
    """Immutable input DTO capturing a single order placement request."""

    customer_id: str
    sku: str
    quantity: int
    unit_price: float = 0.0


@dataclass
class OrderResult:
    """Output DTO describing the outcome of an order placement."""

    order_id: str
    status: str
    total: float


class OrderPlacementService:
    """Business logic coordinating repositories, gateways and domain entities."""

    def __init__(
        self,
        repository: OrderRepository,
        gateway: PaymentGateway,
        pricing: PricingPolicy = None,
    ) -> None:
        """Wire the service with persistence, payment and pricing collaborators."""
        self._repository = repository
        self._gateway = gateway
        self._pricing = pricing or PricingPolicy()

    def place_order(self, request: OrderRequest) -> OrderResult:
        """Validate the request, charge payment and persist a confirmed order."""
        if not request.customer_id:
            raise ValueError("customer_id is required")
        if request.quantity <= 0:
            raise ValueError("quantity must be positive")

        order = Order(
            order_id=self._next_id(),
            customer_id=request.customer_id,
            sku=request.sku,
            quantity=request.quantity,
            unit_price=request.unit_price,
        )
        order.total = self._pricing.calculate(order)

        if not order.is_valid():
            order.status = OrderStatus.REJECTED
            self._repository.save(order)
            return OrderResult(order.order_id, order.status.value, order.total)

        payment_ok = self._gateway.charge(order.customer_id, order.total)
        if not payment_ok:
            order.status = OrderStatus.PAYMENT_FAILED
            self._repository.save(order)
            return OrderResult(order.order_id, order.status.value, order.total)

        order.status = OrderStatus.CONFIRMED
        self._repository.save(order)
        return OrderResult(order.order_id, order.status.value, order.total)

    def list_orders(self) -> List[Order]:
        """Return all previously persisted orders."""
        return self._repository.list_all()

    def _next_id(self) -> str:
        """Generate a monotonically increasing order identifier."""
        return f"ORD-{self._repository.count() + 1:05d}"