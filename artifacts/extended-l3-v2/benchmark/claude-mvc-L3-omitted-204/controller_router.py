"""Router dispatching incoming action requests to the appropriate controller."""


class RequestRouter:
    """Dispatches action-based requests to registered controller methods."""

    def __init__(self, user_controller, order_controller):
        self._routes = {
            "register_user": user_controller.register,
            "show_user": user_controller.show,
            "place_order": order_controller.place_order,
            "show_order": order_controller.show,
        }

    def dispatch(self, action, request):
        """Route a request to its handler and return the rendered result."""
        handler = self._routes.get(action)
        if handler is None:
            return {"status": "error", "type": "RoutingError", "message": f"unknown action '{action}'"}
        return handler(request)