"""Driving adapter exposing the order placement feature via a simple CLI/demo."""
from adapters_composition_root import build_order_controller


class OrderCLI:
    """A minimal command-line front-end for placing and inspecting orders."""

    def __init__(self, controller):
        self._controller = controller

    def run_demo(self) -> None:
        """Run a scripted demonstration of placing and fetching an order."""
        request = {
            "customer_id": "cust-1",
            "customer_name": "Ada Lovelace",
            "customer_email": "ada@example.com",
            "items": [
                {"product_id": "widget", "quantity": 2, "unit_price": "9.99"},
                {"product_id": "gadget", "quantity": 1, "unit_price": "19.99"},
            ],
        }
        place_response = self._controller.handle_place_order(request)
        print("Place order response:", place_response)

        if place_response.get("status") == 201:
            order_id = place_response["order_id"]
            fetch_response = self._controller.handle_get_order(order_id)
            print("Fetch order response:", fetch_response)


def main() -> None:
    """Entry point wiring the CLI to the composition root."""
    controller = build_order_controller()
    cli = OrderCLI(controller)
    cli.run_demo()


if __name__ == "__main__":
    main()