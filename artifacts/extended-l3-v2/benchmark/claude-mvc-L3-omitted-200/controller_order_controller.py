"""Controller translating raw order-related requests into service calls."""


class OrderController:
    """Handles incoming requests related to order placement and lifecycle."""

    def __init__(self, order_service, view):
        self._service = order_service
        self._view = view

    def handle_place_order(self, request):
        try:
            user_id = request["user_id"]
            items = request["items"]  # list of (product_id, quantity)
            order = self._service.place_order(user_id, items)
            payload = {
                "status": "ok",
                "order_id": order.order_id,
                "total": order.total(),
                "order_status": order.status,
            }
        except (ValueError, LookupError, KeyError) as exc:
            payload = {"status": "error", "message": str(exc)}
        return self._view.render(payload)

    def handle_get_order(self, request):
        try:
            order = self._service.get_order(request["order_id"])
            payload = {
                "status": "ok",
                "order_id": order.order_id,
                "user_id": order.user_id,
                "total": order.total(),
                "order_status": order.status,
                "items": [(i.product_id, i.quantity) for i in order.items],
            }
        except (LookupError, KeyError) as exc:
            payload = {"status": "error", "message": str(exc)}
        return self._view.render(payload)

    def handle_cancel_order(self, request):
        try:
            order = self._service.cancel_order(request["order_id"])
            payload = {
                "status": "ok",
                "order_id": order.order_id,
                "order_status": order.status,
            }
        except (ValueError, LookupError, KeyError) as exc:
            payload = {"status": "error", "message": str(exc)}
        return self._view.render(payload)