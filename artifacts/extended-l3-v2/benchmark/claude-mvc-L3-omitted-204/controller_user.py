"""Controller handling user registration requests."""

from model_exceptions import DomainError


class UserController:
    """Coordinates user registration requests between the service and view layers."""

    def __init__(self, user_service, view):
        self._service = user_service
        self._view = view

    def register(self, request):
        """Handle a registration request dict and return a rendered response."""
        try:
            username = request.get("username")
            email = request.get("email")
            balance = request.get("balance", 0.0)
            user = self._service.register_user(username, email, balance)
            return self._view.render_user(user)
        except DomainError as exc:
            return self._view.render_error(exc)

    def show(self, request):
        """Handle a request to look up a user by id."""
        try:
            user_id = request.get("user_id")
            user = self._service.get_user(user_id)
            return self._view.render_user(user)
        except DomainError as exc:
            return self._view.render_error(exc)