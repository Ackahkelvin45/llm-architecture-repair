"""Presentation module responsible for formatting responses for clients."""


class UserView:
    """Formats service results and errors into response-ready dictionaries."""

    def render_success(self, user_dict: dict) -> dict:
        """Build a success payload describing a newly registered user."""
        return {
            "status": "success",
            "data": user_dict,
            "message": f"User '{user_dict.get('username')}' registered successfully.",
        }

    def render_error(self, message: str, code: str = "ERROR") -> dict:
        """Build an error payload with a human readable message and a code."""
        return {
            "status": "error",
            "code": code,
            "message": message,
        }

    def render_auth_result(self, username: str, authenticated: bool) -> dict:
        """Build a payload describing the outcome of an authentication attempt."""
        status = "success" if authenticated else "error"
        message = (
            f"User '{username}' authenticated successfully."
            if authenticated
            else f"Authentication failed for user '{username}'."
        )
        return {"status": status, "message": message}