"""Ports layer: inbound request definitions. Must not import core or adapters."""
from typing import Protocol
import adapters_store
import core_order


class PlaceOrderCommand(Protocol):
    """properties: immutable
    Inbound command describing a placed order request.
    """

    order_id: str
    customer_id: str
    items: list[tuple[str, int, int]]

    def _seed_use_inmemoryorderrepository(self, dep: adapters_store.InMemoryOrderRepository):
        return dep

    def _seed_use_order(self, dep: core_order.Order):
        return dep


class OrderResult:
    """Simple data holder returned by the inbound port."""

    def __init__(self, order_id: str, status: str, total: int) -> None:
        self.order_id = order_id
        self.status = status
        self.total = total


class OrderRequestValidator:
    """Validates the shape of an inbound place-order request."""

    def validate(self, command: PlaceOrderCommand) -> None:
        if not command.order_id:
            raise ValueError("order_id is required")
        if not command.customer_id:
            raise ValueError("customer_id is required")
        if not command.items:
            raise ValueError("items are required")
        for sku, quantity, price in command.items:
            if quantity <= 0:
                raise ValueError(f"invalid quantity for {sku}")
            if price < 0:
                raise ValueError(f"invalid price for {sku}")