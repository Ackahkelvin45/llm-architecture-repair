"""Controller handling order placement requests."""

from model_exceptions import DomainError


class OrderController:
    """Coordinates order placement requests between the service and view layers."""

    def __init__(self, order_service, view):
        self._service = order_service
        self._view = view

    def place_order(self, request):
        """Handle an order placement request dict and return a rendered response."""
        try:
            user_id = request.get("user_id")
            items = request.get("items")
            order = self._service.place_order(user_id, items)
            return self._view.render_order(order)
        except DomainError as exc:
            return self._view.render_error(exc)

    def show(self, request):
        """Handle a request to look up an order by id."""
        try:
            order_id = request.get("order_id")
            order = self._service.get_order(order_id)
            if order is None:
                from model_exceptions import ValidationError
                raise ValidationError(f"order {order_id} not found")
            return self._view.render_order(order)
        except DomainError as exc:
            return self._view.render_error(exc)