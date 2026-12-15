"""In-memory persistence adapters used by the composition root."""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import count
from typing import Dict, List, Optional

from domain_entity import CustomerId, Money, Order, OrderId, Product, Sku


@dataclass
class InMemoryDatabase:
    """Shared mutable state mirroring a simple relational database."""

    customers: Dict[str, CustomerId] = field(default_factory=dict)
    products: Dict[str, Product] = field(default_factory=dict)
    prices: Dict[str, Money] = field(default_factory=dict)
    orders: Dict[str, Order] = field(default_factory=dict)
    committed_orders: List[Order] = field(default_factory=list)
    _order_counter: count = field(default_factory=lambda: count(1000))
    _pending: List[Order] = field(default_factory=list)

    def allocate_order_id(self) -> OrderId:
        """Allocate a fresh order identity."""
        return OrderId(f"ORD-{next(self._order_counter)}")


class InMemoryCustomerRepository:
    """Customer repository backed by `InMemoryDatabase`."""

    def __init__(self, database: InMemoryDatabase) -> None:
        self._db = database

    def exists(self, customer_id: CustomerId) -> bool:
        """Return True when `customer_id` is registered."""
        return customer_id.value in self._db.customers

    def register(self, customer_id: CustomerId) -> None:
        """Register a customer, used by seeding code."""
        self._db.customers[customer_id.value] = customer_id


class InMemoryProductCatalog:
    """Product catalog backed by `InMemoryDatabase`."""

    def __init__(self, database: InMemoryDatabase) -> None:
        self._db = database

    def find_by_sku(self, sku: Sku) -> Optional[Product]:
        """Return the product for `sku` or None when absent."""
        return self._db.products.get(sku.value)

    def register(self, product: Product, price: Money) -> None:
        """Register a product together with its canonical price."""
        self._db.products[product.sku.value] = product
        self._db.prices[product.sku.value] = price


class InMemoryOrderRepository:
    """Order repository backed by `InMemoryDatabase`."""

    def __init__(self, database: InMemoryDatabase) -> None:
        self._db = database
        self._pending: List[Order] = []

    def next_identity(self) -> OrderId:
        """Allocate the next order identity."""
        return self._db.allocate_order_id()

    def price_for(self, sku: Sku) -> Money:
        """Return the canonical price for `sku`."""
        price = self._db.prices.get(sku.value)
        if price is None:
            raise KeyError(f"no price registered for sku {sku.value}")
        return price

    def save(self, order: Order) -> None:
        """Stage `order` for commit within the current transaction."""
        self._db.orders[order.identity.value] = order
        self._pending.append(order)

    def pending(self) -> List[Order]:
        """Return orders staged in the current transaction."""
        return list(self._pending)

    def clear_pending(self) -> None:
        """Drop staged orders without committing them."""
        self._pending.clear()