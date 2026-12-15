"""Controller translating raw user-registration requests into service calls."""


class UserController:
    """Handles incoming requests related to user accounts."""

    def __init__(self, user_service, view):
        self._service = user_service
        self._view = view

    def handle_register(self, request):
        try:
            username = request["username"]
            email = request["email"]
            user = self._service.register_user(username, email)
            payload = {
                "status": "ok",
                "user_id": user.user_id,
                "username": user.username,
                "email": user.email,
            }
        except (ValueError, KeyError) as exc:
            payload = {"status": "error", "message": str(exc)}
        return self._view.render(payload)

    def handle_get_user(self, request):
        try:
            user = self._service.get_user(request["user_id"])
            payload = {
                "status": "ok",
                "user_id": user.user_id,
                "username": user.username,
                "email": user.email,
            }
        except (LookupError, KeyError) as exc:
            payload = {"status": "error", "message": str(exc)}
        return self._view.render(payload)