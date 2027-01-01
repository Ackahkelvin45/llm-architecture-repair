"""View layer: formats data into response-ready structures."""


class UserView:
    """Renders User-related data into plain dict responses (JSON-like)."""

    def render_success(self, user):
        """Build a success payload for a newly registered user."""
        return {
            "status": "success",
            "data": user.to_dict(),
        }

    def render_error(self, message, status="error"):
        """Build an error payload with a human-readable message."""
        return {
            "status": status,
            "error": message,
        }

    def render_user_list(self, users):
        """Build a payload listing multiple users."""
        return {
            "status": "success",
            "data": [user.to_dict() for user in users],
        }