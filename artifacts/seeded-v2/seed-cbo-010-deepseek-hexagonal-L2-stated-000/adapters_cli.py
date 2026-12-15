"""Driving adapter: a thin CLI-style caller of the driving port.

This adapter depends only on the driving port protocol and on the
composition root factory; it does not import the core internals.
"""

from __future__ import annotations

from ports_driver import OrderPlacementUseCase
from adapters_wiring import build_order_service


class OrderCli:
    """Simple command-line style adapter for order placement.

    properties: stateless
    """

    def __init__(self, use_case: OrderPlacementUseCase | None = None) -> None:
        """Accept an injected use case or build the default wiring."""
        if use_case is None:
            service, _, _ = build_order_service({"WIDGET": 10, "GADGET": 5})
            use_case = service
        self._use_case = use_case

    def run(self, customer_id: str, raw_items: list[str]) -> str:
        """Parse ``sku:qty:price`` strings and place the order."""
        items: list[tuple[str, int, int]] = []
        for raw in raw_items:
            sku, qty, price = raw.split(":")
            items.append((sku, int(qty), int(price)))

        order = self._use_case.place_order(customer_id, items)
        return f"{order.order_id} {order.status} {order.total_cents}"