from model_order_service import OrderService
from view_order_view import OrderView
from model_exceptions import ApplicationError


class OrderController:
    """Handles incoming order placement/lookup requests and coordinates model and view."""

    def __init__(self, order_service: OrderService, view: OrderView = None):
        self._service = order_service
        self._view = view or OrderView()

    def handle_place_order(self, payload: dict):
        try:
            user_id = payload.get("user_id")
            items = payload.get("items")
            order = self._service.place_order(user_id, items)
            return self._view.render_order_success(order)
        except ApplicationError as exc:
            return self._view.render_error(exc)

    def handle_get_order(self, order_id):
        try:
            order = self._service.get_order(order_id)
            return self._view.render_order_success(order)
        except ApplicationError as exc:
            return self._view.render_error(exc)