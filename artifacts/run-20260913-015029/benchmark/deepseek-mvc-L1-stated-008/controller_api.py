"""HTTP-facing controller that translates requests into service calls."""

import json

from controller_order import OrderService
from view_http import OrderView


class OrderController:
    """Handles request payloads, invoking the service and returning view output."""

    def __init__(self, service=None, view=None):
        """Wire the controller with an order service and a view."""
        self._service = service or OrderService()
        self._view = view or OrderView()

    def handle_place_order(self, payload):
        """Process a raw JSON order payload and produce a response."""
        try:
            data = json.loads(payload)
            order = self._service.place_order(data["customer_email"], data["items"])
        except (ValueError, KeyError, json.JSONDecodeError) as exc:
            return self._view.render_error(str(exc), 422)
        return self._view.render_order(order, 201)

    def handle_get_order(self, order_id):
        """Process a lookup request for a single order."""
        try:
            order = self._service.get_order(order_id)
        except LookupError as exc:
            return self._view.render_error(str(exc), 404)
        return self._view.render_order(order, 200)

    def handle_list_orders(self):
        """Process a request listing all orders."""
        return self._view.render_orders(self._service.list_orders(), 200)