"""View layer: responsible for presenting results back to a caller
(e.g. formatting API-style responses). This module MUST NOT import model.
"""


class RegistrationView:
    """Formats registration outcomes into presentation-ready structures.

    Keeps all display/formatting concerns out of the controller and model
    layers, per the MVC separation of concerns.
    """

    def render_success(self, user_dict: dict) -> dict:
        """Build a success response payload from a plain user dict."""
        return {
            "status": "success",
            "message": f"User '{user_dict['username']}' registered successfully.",
            "data": user_dict,
        }

    def render_error(self, error_message: str) -> dict:
        """Build an error response payload."""
        return {"status": "error", "message": error_message, "data": None}

    def render_user_list(self, user_dicts: list) -> dict:
        """Build a response payload listing multiple users."""
        return {
            "status": "success",
            "message": f"{len(user_dicts)} user(s) found.",
            "data": user_dicts,
        }

    def print_response(self, response: dict) -> None:
        """Pretty-print a response dict to stdout (console presentation)."""
        print(f"[{response['status'].upper()}] {response['message']}")
        if response["data"] is not None:
            print(f"  -> {response['data']}")