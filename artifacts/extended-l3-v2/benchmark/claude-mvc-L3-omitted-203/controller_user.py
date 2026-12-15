"""Controller handling incoming user-registration requests."""

from model_exceptions import MVCError


class UserController:
    """Coordinates between the UserService (Model) and the ConsoleView (View)."""

    def __init__(self, user_service, view):
        self._user_service = user_service
        self._view = view

    def register(self, name, email, initial_balance=0.0):
        try:
            user = self._user_service.register_user(name, email, initial_balance)
        except MVCError as exc:
            self._view.show_error(str(exc))
            return None
        self._view.show_user(user)
        return user