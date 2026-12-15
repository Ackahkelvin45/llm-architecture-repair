"""Serialization layer for order data.

The view converts domain objects into primitive, transport-ready
structures. It holds presentation concerns only.
"""

from model_order import Order


class OrderView:
    """Renders orders as JSON-serializable dictionaries."""

    def render_order(self, order: Order) -> dict:
        """Return a dict representation of an order with its totals."""
        return {
            "order_id": order.order_id,
            "customer": order.customer,
            "status": order.status,
            "created_at": order.created_at.isoformat(),
            "lines": [
                {
                    "product_id": line.product_id,
                    "quantity": line.quantity,
                    "unit_price": line.unit_price,
                    "subtotal": line.subtotal(),
                }
                for line in order.lines
            ],
            "total": order.total(),
        }