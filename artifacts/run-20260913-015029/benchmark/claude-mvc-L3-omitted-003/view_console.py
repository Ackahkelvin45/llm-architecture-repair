"""Presentation/view module.

Responsible for formatting data to be shown to a client. In a real
web application this could render JSON/HTML; here it produces plain
dictionaries suitable for printing or sending as an API response.
"""

from model_user import User


class RegistrationView:
    """Formats responses related to the user registration use case."""

    def render_success(self, user: User) -> dict:
        """Build a success response payload for a newly registered user."""
        return {
            "status": "success",
            "message": f"User '{user.username}' registered successfully.",
            "data": user.to_dict(),
        }

    def render_error(self, message: str) -> dict:
        """Build an error response payload."""
        return {
            "status": "error",
            "message": message,
            "data": None,
        }

    def print_response(self, response: dict) -> None:
        """Pretty-print a response dict to the console."""
        status = response.get("status", "unknown").upper()
        print(f"[{status}] {response.get('message')}")
        if response.get("data"):
            print(f"    Data: {response['data']}")