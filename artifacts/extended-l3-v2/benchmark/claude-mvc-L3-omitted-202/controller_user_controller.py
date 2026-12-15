"""Controller translating raw requests into user service calls and view renderings."""

from model_exceptions import DomainError


class UserController:
    """Handles incoming user-related requests and delegates to the service layer."""

    def __init__(self, user_service, view):
        self._service = user_service
        self._view = view

    def handle_register(self, request):
        try:
            user = self._service.register(request["username"], request["email"])
            return self._view.render_user(user)
        except DomainError as exc:
            return self._view.render_error(str(exc))

    def handle_get_user(self, request):
        try:
            user = self._service.get_user(request["user_id"])
            return self._view.render_user(user)
        except DomainError as exc:
            return self._view.render_error(str(exc))