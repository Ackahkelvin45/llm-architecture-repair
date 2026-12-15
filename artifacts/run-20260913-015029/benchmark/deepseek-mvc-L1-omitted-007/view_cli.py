"""A thin text view rendering controller responses to the console."""

from controller_order import OrderController


class OrderConsoleView:
    """Format controller results as human-readable console output."""

    def __init__(self, controller: OrderController) -> None:
        """Wire the view to the controller it renders results from."""
        self._controller = controller

    @staticmethod
    def _money(cents: int) -> str:
        """Render integer cents as a dollar string."""
        return f"${cents / 100:.2f}"

    def show_result(self, result: dict) -> str:
        """Render a controller result dictionary to a string."""
        if not result.get("ok"):
            line = f"ERROR: {result.get('error', 'unknown error')}"
        else:
            line = (
                f"Order {result['order_id']} [{result['status']}] "
                f"total {self._money(result['total_cents'])}"
            )
        print(line)
        return line

    def run_demo(self, customer_id: str) -> str:
        """Drive a full order flow through the controller and render it."""
        self.show_result(self._controller.create_order(customer_id))
        self.show_result(
            self._controller.add_item("ORD-0001", "widget", 3, 1250)
        )
        return self.show_result(self._controller.checkout("ORD-0001"))