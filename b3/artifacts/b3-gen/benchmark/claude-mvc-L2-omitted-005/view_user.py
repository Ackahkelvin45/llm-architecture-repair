"""View layer: formats data returned to clients of the backend feature."""


class UserView:
    """Formats user-related data into response dictionaries (JSON-ready)."""

    def render_success(self, user):
        """Build a success response payload for a newly registered user."""
        return {
            "status": "success",
            "data": user.to_dict(),
        }

    def render_error(self, message, code="error"):
        """Build an error response payload with a given message/code."""
        return {
            "status": "error",
            "code": code,
            "message": message,
        }

    def render_user_list(self, users):
        """Build a response payload listing multiple users."""
        return {
            "status": "success",
            "data": [user.to_dict() for user in users],
        }

    def render_not_found(self, username):
        """Build a standard 'not found' response for a missing user."""
        return {
            "status": "error",
            "code": "not_found",
            "message": f"User '{username}' was not found.",
        }