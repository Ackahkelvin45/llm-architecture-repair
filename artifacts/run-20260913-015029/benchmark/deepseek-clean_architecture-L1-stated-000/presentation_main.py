"""Presentation entry point: wires dependencies and runs a demo request.

This composition root is the only place that knows about all layers. It
assembles the object graph and invokes the presentation controller.
"""

from application_service import OrderService
from infrastructure_store import OrderRepository
from presentation_api import OrderApiController, OrderReportController


class ApplicationBootstrap:
    """Composes the layers and runs a sample order-placement flow."""

    def __init__(self) -> None:
        """Build the wiring graph for the application."""
        self._repository = OrderRepository()
        self._service = OrderService(self._repository)
        self._order_api = OrderApiController(self._service)
        self._report_api = OrderReportController(self._service)

    def run(self) -> None:
        """Execute a demonstration of the order API."""
        response = self._order_api.place_order(
            {
                "customer_id": "cust-123",
                "items": [
                    {"sku": "WIDGET-1", "quantity": 2, "unit_price": 9.99},
                    {"sku": "GADGET-7", "quantity": 1, "unit_price": 24.50},
                ],
            }
        )
        print("place_order ->", response)

        order_id = response.get("order_id")
        if order_id:
            print("get_order  ->", self._report_api.get_order(order_id))


if __name__ == "__main__":
    ApplicationBootstrap().run()