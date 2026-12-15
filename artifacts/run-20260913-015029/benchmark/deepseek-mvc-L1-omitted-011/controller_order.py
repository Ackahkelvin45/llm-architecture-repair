"""HTTP-style controller for the order workflow.

The controller translates incoming requests into service calls and
delegates all rendering to the view. It contains no business rules.
"""

from model_service import OrderService
from view_order import OrderView


class OrderController:
    """Routes order-related requests to the service and view."""

    def __init__(self, service: OrderService, view: OrderView) -> None:
        self._service = service
        self._view = view

    def create_order(self, request: dict) -> tuple[int, dict]:
        """Handle order creation requests."""
        try:
            order = self._service.create_order(request.get("customer_id", ""))
        except ValueError as exc:
            return 400, self._view.render_error(str(exc))
        return 201, self._view.render_success("order created", order)

    def add_item(self, request: dict) -> tuple[int, dict]:
        """Handle add-item requests against a draft order."""
        try:
            order = self._service.add_item(
                request.get("order_id", ""),
                request.get("sku", ""),
                request.get("name", ""),
                int(request.get("unit_price_cents", 0)),
                int(request.get("quantity", 0)),
            )
        except (ValueError, TypeError) as exc:
            return 400, self._view.render_error(str(exc))
        except LookupError as exc:
            return 404, self._view.render_error(str(exc))
        return 200, self._view.render_success("item added", order)

    def place_order(self, request: dict) -> tuple[int, dict]:
        """Handle requests to finalise a draft order."""
        try:
            order = self._service.place_order(request.get("order_id", ""))
        except ValueError as exc:
            return 400, self._view.render_error(str(exc))
        except LookupError as exc:
            return 404, self._view.render_error(str(exc))
        return 200, self._view.render_success("order placed", order)

    def get_order(self, request: dict) -> tuple[int, dict]:
        """Handle single-order lookups."""
        order = self._service.get_order(request.get("order_id", ""))
        if order is None:
            return 404, self._view.render_error("order not found")
        return 200, self._view.render_success("order retrieved", order)

    def list_orders(self, request: dict) -> tuple[int, dict]:
        """Handle listing of all orders."""
        orders = self._service.list_orders()
        return 200, {"status": "ok", "orders": self._view.render_many(orders)}