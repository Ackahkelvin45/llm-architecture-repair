from presentation_api import OrderApiController


class OrderCli:
    """Simple command-line front end that delegates to the OrderApiController."""

    def __init__(self, controller: OrderApiController):
        self._controller = controller

    def place_order(self, customer_id: str, items: list) -> dict:
        """Places an order for the given customer with the provided item list."""
        payload = {"customer_id": customer_id, "items": items}
        result = self._controller.handle_place_order(payload)
        self._print_result(result)
        return result

    def get_order(self, order_id: str) -> dict:
        """Fetches and prints details for the given order id."""
        result = self._controller.handle_get_order(order_id)
        self._print_result(result)
        return result

    def cancel_order(self, order_id: str) -> dict:
        """Cancels and prints the outcome for the given order id."""
        result = self._controller.handle_cancel_order(order_id)
        self._print_result(result)
        return result

    def list_orders(self) -> dict:
        """Lists and prints every order currently stored."""
        result = self._controller.handle_list_orders()
        self._print_result(result)
        return result

    def _print_result(self, result: dict) -> None:
        """Prints a formatted representation of a controller result."""
        print(result)