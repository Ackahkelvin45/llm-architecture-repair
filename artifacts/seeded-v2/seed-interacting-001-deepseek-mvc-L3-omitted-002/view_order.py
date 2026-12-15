"""View layer for order results.

The view renders plain dictionaries produced by the controller into
human-readable text. In a real system this might be JSON or HTML; here it
is text so the feature can be exercised from the command line.
"""

from typing import Dict


class OrderView:
    """Formats controller responses for display."""

    def render(self, response: Dict) -> str:
        """Render a controller response dictionary as a string."""
        if response.get("status") != "ok":
            return f"ERROR: {response.get('message', 'unknown error')}"

        if "order" in response:
            return self._render_order(response["order"])
        if "orders" in response:
            return self._render_orders(response["orders"])
        return "(no content)"

    @staticmethod
    def _render_order(order: Dict) -> str:
        """Render a single order dictionary."""
        lines = [f"Order {order['order_id']} for customer {order['customer_id']}"]
        for line in order["lines"]:
            lines.append(
                f"  - {line['sku']} x{line['quantity']} "
                f"@ {line['unit_price_cents']}c = {line['line_total_cents']}c"
            )
        lines.append(f"  Total: {order['total_cents']}c")
        return "\n".join(lines)

    def _render_orders(self, orders: list) -> str:
        """Render a list of order dictionaries."""
        if not orders:
            return "(no orders)"
        return "\n\n".join(self._render_order(order) for order in orders)