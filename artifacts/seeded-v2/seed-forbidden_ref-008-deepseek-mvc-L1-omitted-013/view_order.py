"""View layer for order placement.

Renders controller results as text. It only consumes the dicts produced by
the controller and makes no decisions about business logic.
"""

from controller_order import OrderController
import model_service


class OrderConsoleView:
    """Renders order results to the console as human-readable text."""

    def __init__(self, controller: OrderController) -> None:
        self._controller = controller

    def place_order(
        self, order_id: str, customer_id: str, items: list[dict]
    ) -> str:
        """Submit a request and render the outcome."""
        result = self._controller.create_order(
            {"order_id": order_id, "customer_id": customer_id, "items": items}
        )
        return self.render(result)

    def show_order(self, order_id: str) -> str:
        """Fetch an order and render the outcome."""
        return self.render(self._controller.show_order(order_id))

    @staticmethod
    def render(result: dict) -> str:
        """Turn a controller result dict into a display string."""
        status = result["status"]
        if status >= 400:
            return f"[{status}] ERROR: {result['error']}"

        order = result["order"]
        lines = [f"  {line['sku']} x{line['quantity']} "
                 f"= {line['subtotal_cents']} cents"
                 for line in order["lines"]]
        header = f"[{status}] Order {order['order_id']} "
        header += f"for {order['customer_id']}"
        footer = f"  TOTAL: {order['total_cents']} cents"
        return "\n".join([header, *lines, footer])
    def _seed_use_orderservice(self, dep: model_service.OrderService):
        return dep
