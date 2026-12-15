"""Inbound adapter exposing the core service through a simple command-line facade."""

from __future__ import annotations

from typing import Dict

from core_entity import Order
from core_service import OrderPlacementService


class OrderCliAdapter:
    """Inbound adapter that drives order placement and renders plain-text results."""

    def __init__(self, service: OrderPlacementService) -> None:
        self._service = service

    def run(self, commands: list) -> str:
        """Execute a sequence of command tuples and return the rendered output."""
        output = []
        for command in commands:
            output.append(self._dispatch(command))
        return "\n".join(output)

    def _dispatch(self, command: tuple) -> str:
        name = command[0]
        if name == "create":
            order = self._service.create_draft(command[1])
            return f"created {order.order_id} for {order.customer_id}"
        if name == "add":
            _, order_id, product_id, quantity, price = command
            order = self._service.add_item(order_id, product_id, quantity, price)
            return f"added {product_id} x{quantity} to {order.order_id} total={order.total().amount}"
        if name == "place":
            order = self._service.place_order(command[1])
            return f"placed {order.order_id} status={order.status} total={order.total().amount}"
        raise ValueError(f"Unknown command: {name}")

    def describe(self, order_id: str) -> str:
        """Render a human-readable summary of an order."""
        order = self._service.get_order(order_id)
        if order is None:
            return f"order {order_id} not found"
        return self._render(order)

    def _render(self, order: Order) -> str:
        lines = [f"Order {order.order_id} ({order.status}) customer={order.customer_id}"]
        for line in order.lines:
            lines.append(
                f"  - {line.product_id} x{line.quantity} @ {line.unit_price.amount} = {line.line_total().amount}"
            )
        lines.append(f"  total: {order.total().amount}")
        return "\n".join(lines)


def build_cli(service: OrderPlacementService) -> OrderCliAdapter:
    """Factory that wires an order placement service into a CLI adapter."""
    return OrderCliAdapter(service)