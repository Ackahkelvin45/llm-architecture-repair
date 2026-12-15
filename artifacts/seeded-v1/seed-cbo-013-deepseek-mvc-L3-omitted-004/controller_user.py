"""Controller layer: orchestrates the registration use case.

The controller translates incoming requests into calls on the service and
formats the outcome, keeping HTTP-ish concerns out of the model.
"""


class UserController:
    """Handles registration requests by delegating to UserService."""

    def __init__(self, user_service):
        self._user_service = user_service

    def register(self, payload):
        """Handle a registration request and return an (status, body) tuple."""
        username = payload.get("username")
        email = payload.get("email")
        password = payload.get("password")

        try:
            user = self._user_service.register_user(username, email, password)
        except ValueError as exc:
            return 400, {"error": str(exc)}

        return 201, {"user": user.to_dict()}

    def get_user(self, user_id):
        """Handle a lookup request for a single user."""
        user = self._user_service.get_user(user_id)
        if user is None:
            return 404, {"error": "user not found"}
        return 200, {"user": user.to_dict()}