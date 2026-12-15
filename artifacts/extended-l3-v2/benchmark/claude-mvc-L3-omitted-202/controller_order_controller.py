"""Controller translating raw requests into order service calls and view renderings."""

from model_exceptions import DomainError


class OrderController:
    """Handles incoming order-related requests and delegates to the service layer."""

    def __init__(self, order_service, view):
        self._service = order_service
        self._view = view

    def handle_place_order(self, request):
        try:
            order = self._service.place_order(request["user_id"], request["items"])
            return self._view.render_order(order)
        except DomainError as exc:
            return self._view.render_error(str(exc))

    def handle_get_order(self, request):
        try:
            order = self._service.get_order(request["order_id"])
            return self._view.render_order(order)
        except DomainError as exc:
            return self._view.render_error(str(exc))

    def handle_list_orders(self, request):
        orders = self._service.list_orders_for_user(request["user_id"])
        return self._view.render_orders(orders)