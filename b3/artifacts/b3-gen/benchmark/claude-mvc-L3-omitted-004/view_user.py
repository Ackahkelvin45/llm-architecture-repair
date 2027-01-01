"""View layer: formats data for presentation to API clients."""


class UserView:
    """Formats service/controller results into response-ready dictionaries."""

    def render_success(self, user):
        """Build a success response payload for a newly registered user."""
        return {
            "status": "success",
            "message": "User registered successfully.",
            "data": user.to_dict(),
        }

    def render_error(self, message, status_code=400):
        """Build an error response payload."""
        return {
            "status": "error",
            "message": message,
            "code": status_code,
        }

    def render_user_list(self, users):
        """Build a payload listing multiple users."""
        return {
            "status": "success",
            "data": [user.to_dict() for user in users],
        }