"""Service layer holding the business logic that spans the order use cases."""

from typing import Dict, List

from controller_order import OrderController


class OrderService:
    """Application-level business logic for placing and pricing orders."""

    def __init__(self, controller: OrderController) -> None:
        """Wire the service to an order controller."""
        self._controller = controller

    def place_order(
        self, customer_id: str, items: List[Dict[str, object]]
    ) -> Dict[str, object]:
        """Place an order from a list of item dicts and return its summary.

        Args:
            customer_id: The customer placing the order.
            items: Each dict must contain product_id, quantity and unit_price.

        Returns:
            A summary dict describing the newly submitted order.
        """
        order = self._controller.create_order(customer_id)
        for item in items:
            self._controller.add_item(
                order.order_id,
                str(item["product_id"]),
                int(item["quantity"]),
                float(item["unit_price"]),
            )
        self._controller.submit_order(order.order_id)
        return self._controller.list_order_summary(order.order_id)

    def calculate_total(self, items: List[Dict[str, object]]) -> float:
        """Compute the total of raw item dicts without persisting anything."""
        total = 0.0
        for item in items:
            total += int(item["quantity"]) * float(item["unit_price"])
        return total