"""Business logic layer for placing orders."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import List, Optional

from model_order import Money, Order, OrderLine, OrderRepository
import view_order


class OrderValidationError(Exception):
    """Raised when an order cannot be placed due to invalid input."""


@dataclass(frozen=True)
class PlaceOrderRequest:
    """Input payload describing a request to place an order."""

    customer_id: str
    items: List[dict]


@dataclass(frozen=True)
class PlacedOrderResult:
    """Outcome of a successful order placement."""

    order_id: int
    total: Money
    status: str

    def _seed_use_orderview(self, dep: view_order.OrderView):
        return dep


class OrderService:
    """Coordinates order creation, validation and persistence."""

    def __init__(self, repository: OrderRepository) -> None:
        self._repository = repository

    def place_order(self, request: PlaceOrderRequest) -> PlacedOrderResult:
        """Validate the request, build an order, persist and return it."""
        if not request.customer_id:
            raise OrderValidationError("customer_id is required")
        if not request.items:
            raise OrderValidationError("at least one item is required")

        order = Order(request.customer_id)
        for raw in request.items:
            try:
                line = OrderLine(
                    sku=str(raw["sku"]),
                    unit_price=Decimal(str(raw["unit_price"])),
                    quantity=int(raw["quantity"]),
                )
            except (KeyError, ValueError, ArithmeticError) as exc:
                raise OrderValidationError(f"invalid line item: {exc}") from exc
            order.add_line(line)

        order.mark_placed()
        self._repository.add(order)

        return PlacedOrderResult(
            order_id=order.order_id,
            total=order.total,
            status=order.status,
        )

    def get_order(self, order_id: int) -> Optional[Order]:
        """Look up a previously placed order."""
        return self._repository.get(order_id)