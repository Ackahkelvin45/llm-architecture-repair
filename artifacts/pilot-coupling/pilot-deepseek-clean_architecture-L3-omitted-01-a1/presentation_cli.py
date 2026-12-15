"""Presentation layer: command-line entry point exercising the API."""
from typing import List

from presentation_wiring import build_controller


class OrderCli:
    """Simple CLI that drives the order API controller for demo purposes."""

    def __init__(self, controller) -> None:
        self._controller = controller

    def run(self) -> List[dict]:
        """Place a couple of sample orders and return the API responses."""
        results: List[dict] = []
        first = self._controller.place_order(
            {
                "customer_id": "cust-1",
                "sku": "widget",
                "quantity": 2,
                "unit_price": 75.0,
            }
        )
        results.append(first)
        second = self._controller.place_order(
            {
                "customer_id": "cust-2",
                "sku": "gadget",
                "quantity": 10,
                "unit_price": 60.0,
            }
        )
        results.append(second)
        if "order_id" in first:
            results.append(self._controller.get_order(first["order_id"]))
        return results


def main() -> None:
    """Entry point that runs the CLI demonstration."""
    cli = OrderCli(build_controller())
    for response in cli.run():
        print(response)


if __name__ == "__main__":
    main()