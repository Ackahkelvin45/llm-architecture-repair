"""View layer rendering controller responses as text output."""

from typing import List
import model_order


class OrderView:
    """Renders controller result dictionaries into human-readable text."""

    def render(self, result: dict) -> str:
        """Render a single controller result as a formatted string."""
        if not result.get("ok"):
            return f"[ERROR] {result.get('error', 'unknown error')}"
        return self._render_data(result["data"])

    def render_summary(self, result: dict) -> str:
        """Render a short one-line summary of an order quote."""
        if not result.get("ok"):
            return f"[ERROR] {result.get('error', 'unknown error')}"
        data = result["data"]
        return (
            f"Order {data['order_id']} for {data['customer']}: "
            f"subtotal={data['subtotal']} tax={data['tax']} "
            f"shipping={data['shipping']} total={data['grand_total']}"
        )

    def _render_data(self, data: dict) -> str:
        """Format an order dictionary into a multi-line block."""
        lines: List[str] = [
            f"Order {data['order_id']} ({data['status']}) for {data['customer']}",
        ]
        for line in data["lines"]:
            lines.append(
                f"  - {line['sku']} x{line['quantity']} "
                f"@ {line['unit_price']} = {line['subtotal']}"
            )
        lines.append(f"  items: {data['item_count']}, total: {data['total']}")
        return "\n".join(lines)


_SEED_REF = model_order.OrderLine
