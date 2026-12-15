"""Driving (inbound) adapter exposing the core to a command-line client.

It translates text input into calls on the OrderService, keeping the
core unaware of how it is driven.
"""
from core_service import OrderService


class OrderCli:
    """A tiny text interface over the OrderService use cases."""

    def __init__(self, service: OrderService) -> None:
        """Hold the application service this adapter drives."""
        self._service = service

    def run(self, commands: list) -> list:
        """Execute a list of command strings and return their results.

        Supported commands:
          create <order_id> <customer_id>
          add <order_id> <product_id> <price_cents> <qty>
          place <order_id>
          show <order_id>
        """
        results = []
        for command in commands:
            results.append(self._dispatch(command.strip()))
        return results

    def _dispatch(self, command: str) -> str:
        """Parse and route a single command string."""
        parts = command.split()
        if not parts:
            return "empty command"
        action = parts[0]

        if action == "create":
            _, order_id, customer_id = parts
            self._service.create_order(order_id, customer_id)
            return f"created {order_id}"

        if action == "add":
            _, order_id, product_id, price, qty = parts
            self._service.add_item(order_id, product_id, int(price), int(qty))
            return f"added {product_id} to {order_id}"

        if action == "place":
            _, order_id = parts
            confirmation = self._service.place_order(order_id)
            return f"paid {order_id} via {confirmation}"

        if action == "show":
            _, order_id = parts
            order = self._service._require_order(order_id)
            return f"{order.order_id} {order.status} {order.total_cents()}"

        return f"unknown command: {action}"