"""View layer: formats data returned to clients of the user registration feature."""


class UserView:
    """Builds presentation-ready response payloads for user-related operations."""

    @staticmethod
    def render_success(user_dict: dict) -> dict:
        """Format a successful registration response."""
        return {
            "status": "success",
            "data": user_dict,
        }

    @staticmethod
    def render_error(message: str) -> dict:
        """Format an error response with a human-readable message."""
        return {
            "status": "error",
            "message": message,
        }

    @staticmethod
    def render_user_list(users: list) -> dict:
        """Format a list of users for display."""
        return {
            "status": "success",
            "data": [u.to_dict() for u in users],
            "count": len(users),
        }