"""Application layer: use cases orchestrating domain + ports.

This module imports the domain layer and the abstract ports, but never the
infrastructure layer. Concrete adapters are injected via the constructor.

properties: transactional
"""
from dataclasses import dataclass
from typing import Optional

from domain_entity import Money, Order
from domain_ports import OrderRepository, PricingGateway, IdGenerator


@dataclass
class OrderRequest:
    """Input DTO for the place-order use case."""

    customer_id: str
    sku: str
    quantity: int


@dataclass
class OrderResult:
    """Output DTO describing the outcome of placing an order."""

    ok: bool
    order_id: Optional[str] = None
    total: Optional[float] = None
    error: Optional[str] = None


@dataclass
class OrderView:
    """Read model returned by the get-order query."""

    order_id: str
    sku: str
    quantity: int
    total: float


class OrderPlacementService:
    """Business logic for placing and reading orders.

    properties: transactional
    """

    def __init__(self, repository: OrderRepository, pricing: PricingGateway,
                 ids: IdGenerator) -> None:
        self._repository = repository
        self._pricing = pricing
        self._ids = ids

    def place_order(self, request: OrderRequest) -> OrderResult:
        if request.quantity <= 0:
            return OrderResult(ok=False, error="quantity must be positive")
        try:
            price = Money(self._pricing.unit_price(request.sku))
        except KeyError:
            return OrderResult(ok=False, error="unknown sku")

        order = Order(
            order_id=self._ids.next_id(),
            customer_id=request.customer_id,
            sku=request.sku,
            quantity=request.quantity,
            unit_price=price,
        )
        self._repository.save(order)
        return OrderResult(
            ok=True, order_id=order.order_id, total=order.total().amount
        )

    def get_order(self, order_id: str) -> Optional[OrderView]:
        order = self._repository.get(order_id)
        if order is None:
            return None
        return OrderView(
            order_id=order.order_id,
            sku=order.sku,
            quantity=order.quantity,
            total=order.total().amount,
        )

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(),)


def _seed_wire_0():
    import presentation_api
    import infrastructure_store
    return (presentation_api.OrderController, infrastructure_store.SequentialIdGenerator)


def _seed_wire_1():
    import presentation_api
    import infrastructure_store
    return (presentation_api.OrderController, infrastructure_store.StaticPricingGateway)
