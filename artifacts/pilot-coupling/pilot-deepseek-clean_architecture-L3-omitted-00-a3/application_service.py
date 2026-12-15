"""Application services orchestrating use cases for order placement."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional, Protocol, Sequence

from domain_entity import (
    CustomerId,
    Money,
    Order,
    OrderId,
    OrderLine,
    Product,
    Sku,
)
from domain_policy import DiscountPolicy, NoDiscountPolicy, PricingPolicy
from application_unitofwork import UnitOfWork, UnitOfWorkFactory


class OrderPlacementError(Exception):
    """Raised when an order cannot be placed for a business reason."""


@dataclass(frozen=True)
class OrderLineInput:
    """Request payload describing one requested line of an order."""

    sku: Sku
    quantity: int
    unit_price: Money


@dataclass(frozen=True)
class OrderInput:
    """Request payload for the place-order use case."""

    customer_id: CustomerId
    lines: List[OrderLineInput]
    discount_code: Optional[str] = None


@dataclass(frozen=True)
class OrderResult:
    """Response payload produced after a successful order placement."""

    order_id: OrderId
    customer_id: CustomerId
    total: Money
    lines: List[OrderLine]


class ProductCatalog(Protocol):
    """Outbound port exposing product lookups to the application layer."""

    def find_by_sku(self, sku: Sku) -> Optional[Product]:
        """Return the product for `sku` or None when absent."""


class OrderRepository(Protocol):
    """Outbound port for persisting orders and prices."""

    def next_identity(self) -> OrderId:
        """Allocate the next order identity."""

    def save(self, order: Order) -> None:
        """Persist `order`."""

    def price_for(self, sku: Sku) -> Money:
        """Return the canonical price for `sku`."""


class CustomerRepository(Protocol):
    """Outbound port for validating customers."""

    def exists(self, customer_id: CustomerId) -> bool:
        """Return True when the customer id is known."""


class PlaceOrderService:
    """Business logic for validating a basket and committing a new order."""

    def __init__(
        self,
        unit_of_work_factory: UnitOfWorkFactory,
        pricing: Optional[PricingPolicy] = None,
        discount: Optional[DiscountPolicy] = None,
    ) -> None:
        self._uow_factory = unit_of_work_factory
        self._pricing = pricing or PricingPolicy()
        self._discount = discount or NoDiscountPolicy()

    def place(self, request: OrderInput) -> OrderResult:
        """Validate the request, price the basket, and persist the new order.

        Raises:
            OrderPlacementError: if the customer is unknown, the basket is
                empty, a sku is unknown, or a quantity is invalid.
        """
        with self._uow_factory.create() as uow:
            if not uow.customers.exists(request.customer_id):
                raise OrderPlacementError("unknown customer")

            if not request.lines:
                raise OrderPlacementError("an order needs at least one line")

            order = Order(identity=uow.orders.next_identity(), customer_id=request.customer_id)

            for line_input in request.lines:
                if line_input.quantity <= 0:
                    raise OrderPlacementError("quantity must be positive")

                product = uow.catalog.find_by_sku(line_input.sku)
                if product is None:
                    raise OrderPlacementError(f"unknown sku {line_input.sku.value}")

                canonical_price = uow.orders.price_for(line_input.sku)
                order.add_line(
                    OrderLine(
                        sku=line_input.sku,
                        product_name=product.name,
                        quantity=line_input.quantity,
                        unit_price=canonical_price,
                    )
                )

            subtotal: Money = self._pricing.total_for(order.lines)
            discounted: Money = self._discount.apply(subtotal, request.discount_code)
            order.set_total(discounted)

            uow.orders.save(order)

            return OrderResult(
                order_id=order.identity,
                customer_id=order.customer_id,
                total=order.total,
                lines=order.lines,
            )