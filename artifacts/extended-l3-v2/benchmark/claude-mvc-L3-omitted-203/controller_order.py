"""Controller handling incoming order-placement requests."""

from model_exceptions import MVCError


class OrderController:
    """Coordinates between the OrderService (Model) and the ConsoleView (View)."""

    def __init__(self, order_service, view):
        self._order_service = order_service
        self._view = view

    def place_order(self, user_id, items_data):
        try:
            order = self._order_service.place_order(user_id, items_data)
        except MVCError as exc:
            self._view.show_error(str(exc))
            return None
        self._view.show_order(order)
        return order