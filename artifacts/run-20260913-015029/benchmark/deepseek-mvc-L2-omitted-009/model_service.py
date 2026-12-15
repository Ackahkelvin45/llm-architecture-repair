"""Business logic for accepting and pricing orders."""

from controller_order import OrderController


class OrderService:
    """Service class encapsulating order placement workflows."""

    def __init__(self, controller: OrderController) -> None:
        """Wire the service to an order controller."""
        self._controller = controller

    def place_order(self, order_id: str, customer_id: str, items: list) -> dict:
        """Validate the request and delegate placement to the controller."""
        if not customer_id:
            raise ValueError("customer_id is required")
        if not items:
            raise ValueError("at least one item is required")
        return self._controller.place_order(order_id, customer_id, items)

    def order_summary(self, order_id: str) -> dict:
        """Return a summary of the requested order."""
        return self._controller.get_order(order_id)

    def all_orders(self) -> list:
        """Return summaries for every order."""
        return self._controller.list_orders()