"""View layer: formats data for presentation to clients (e.g. as JSON-ready dicts)."""


class UserView:
    """Renders user-related responses in a client-friendly structure."""

    def render_success(self, user):
        """Build a success response dict for a newly registered user."""
        return {
            "status": "success",
            "data": user.to_dict(),
            "message": "User '{}' registered successfully".format(user.username),
        }

    def render_error(self, message, code="ERROR"):
        """Build an error response dict with a message and error code."""
        return {
            "status": "error",
            "code": code,
            "message": message,
        }