"""View layer: renders order summaries as human-readable text."""

from typing import Dict, List


class OrderConsoleView:
    """Formats order data for display to the user."""

    def render_summary(self, summary: Dict[str, object]) -> str:
        """Render an order summary dict as multi-line text."""
        lines: List[str] = []
        lines.append(f"Order {summary['order_id']}")
        lines.append(f"Customer: {summary['customer_id']}")
        lines.append(f"Status: {summary['status']}")
        for item in summary["items"]:  # type: ignore[union-attr]
            lines.append(
                "  - {product_id} x{quantity} @ {unit_price:.2f} = {subtotal:.2f}".format(
                    product_id=item["product_id"],
                    quantity=item["quantity"],
                    unit_price=item["unit_price"],
                    subtotal=item["subtotal"],
                )
            )
        lines.append(f"Total: {float(summary['total']):.2f}")  # type: ignore[arg-type]
        return "\n".join(lines)

    def render_error(self, message: str) -> str:
        """Render an error message in a consistent format."""
        return f"ERROR: {message}"