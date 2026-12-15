"""View layer: responsible for formatting data returned to clients."""


class UserView:
    """Formats responses related to user registration and lookup.

    In a real backend this might render JSON for an HTTP response;
    here it produces plain Python dictionaries representing the
    payload that would be sent to a client.
    """

    @staticmethod
    def render_success(user_dict: dict) -> dict:
        """Build a success response payload for a registered user."""
        return {
            "status": "success",
            "data": user_dict,
        }

    @staticmethod
    def render_error(message: str) -> dict:
        """Build an error response payload."""
        return {
            "status": "error",
            "message": message,
        }

    @staticmethod
    def render_user_not_found(username: str) -> dict:
        """Build a not-found response payload for a missing user."""
        return {
            "status": "error",
            "message": f"User '{username}' was not found.",
        }