"""View layer: formats data returned to a client (console/API caller)."""


class RegistrationView:
    """Builds response payloads for registration related requests.

    The view is responsible purely for presentation formatting and has
    no knowledge of business rules or persistence.
    """

    def render_success(self, user):
        """Format a successful registration response for a given user."""
        return {
            "status": "success",
            "message": f"User '{user.username}' registered successfully.",
            "data": user.to_dict(),
        }

    def render_error(self, message):
        """Format an error response with the given message."""
        return {
            "status": "error",
            "message": message,
        }