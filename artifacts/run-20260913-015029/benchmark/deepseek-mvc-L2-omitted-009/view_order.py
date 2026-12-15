"""View layer rendering order data for the presentation surface."""

from model_service import OrderService


class OrderView:
    """View that formats service results as human-readable text."""

    def __init__(self, service: OrderService) -> None:
        """Wire the view to an order service."""
        self._service = service

    def place_order(self, order_id: str, customer_id: str, items: list) -> str:
        """Place an order and render a confirmation message."""
        result = self._service.place_order(order_id, customer_id, items)
        return (
            f"Order {result['order_id']} placed for customer {customer_id} "
            f"with total {result['total']:.2f} [{result['status']}]"
        )

    def show_order(self, order_id: str) -> str:
        """Render a single order summary."""
        result = self._service.order_summary(order_id)
        return f"Order {result['order_id']}: {result['status']} total {result['total']:.2f}"

    def show_all(self) -> str:
        """Render every order as a newline-separated block."""
        summaries = self._service.all_orders()
        if not summaries:
            return "No orders."
        return "\n".join(
            f"- {s['order_id']}: {s['status']} total {s['total']:.2f}" for s in summaries
        )