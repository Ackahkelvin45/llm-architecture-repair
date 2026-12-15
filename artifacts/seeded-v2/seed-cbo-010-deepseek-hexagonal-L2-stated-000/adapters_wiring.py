"""Composition root.

Wires core services to adapter implementations without either layer
knowing about the other. This module holds only factory functions.
"""

from __future__ import annotations

from core_order import OrderService
from adapters_inmemory import (
    InMemoryCustomerNotifier,
    InMemoryStockReserver,
    SequentialIdGenerator,
)


def build_order_service(
    initial_stock: dict[str, int] | None = None,
) -> tuple[OrderService, InMemoryStockReserver, InMemoryCustomerNotifier]:
    """Build an OrderService together with its adapters.

    Args:
        initial_stock: initial stock levels keyed by sku.

    Returns:
        A tuple of (service, stock_reserver, notifier).
    """
    stock = InMemoryStockReserver(initial_stock or {})
    notifier = InMemoryCustomerNotifier()
    ids = SequentialIdGenerator()

    service = OrderService(
        reserve_stock=stock.reserve,
        notify_customer=notifier.notify,
        generate_id=ids.new_id,
    )
    return service, stock, notifier