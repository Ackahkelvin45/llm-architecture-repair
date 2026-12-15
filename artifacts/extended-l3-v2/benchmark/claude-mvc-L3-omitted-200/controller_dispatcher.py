"""Dispatcher routing named actions to the appropriate controller methods."""


class Dispatcher:
    """Maps action identifiers to controller handler methods and invokes them."""

    def __init__(self, user_controller, order_controller):
        self._routes = {
            "register_user": user_controller.handle_register,
            "get_user": user_controller.handle_get_user,
            "place_order": order_controller.handle_place_order,
            "get_order": order_controller.handle_get_order,
            "cancel_order": order_controller.handle_cancel_order,
        }

    def dispatch(self, action, request):
        handler = self._routes.get(action)
        if handler is None:
            raise KeyError(f"no route registered for action {action!r}")
        return handler(request)