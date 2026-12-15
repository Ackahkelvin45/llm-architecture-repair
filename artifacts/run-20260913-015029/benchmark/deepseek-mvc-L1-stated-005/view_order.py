"""Presentation layer rendering controller responses for end users."""

from __future__ import annotations

from typing import Dict, Tuple


class OrderView:
    """Renders HTTP-style responses from the controller into text."""

    def render(self, response: Tuple[int, Dict[str, object]]) -> str:
        """Render a (status_code, body) tuple as a human-readable string."""
        status, body = response
        if status == 201:
            return (
                f"Order #{body['order_id']} placed for "
                f"{body['total']} {body['currency']} "
                f"(status: {body['status']})."
            )
        if status == 200:
            return (
                f"Order #{body['order_id']} for customer "
                f"{body['customer_id']} is {body['status']} with "
                f"{body['line_count']} line(s), total "
                f"{body['total']} {body['currency']}."
            )
        return f"Request failed [{status}]: {body.get('error', 'unknown error')}"


class OrderConsoleView:
    """Simple console-facing view wrapper around OrderView."""

    def __init__(self, view: OrderView) -> None:
        self._view = view

    def show(self, response: Tuple[int, Dict[str, object]]) -> None:
        """Print the rendered response to stdout."""
        print(self._view.render(response))