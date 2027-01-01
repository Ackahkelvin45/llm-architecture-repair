"""View layer: formats data for presentation to a client.

This module MUST NOT import model modules; it only receives plain data
(dicts, strings, primitives) from the controller.
"""


class RegistrationView:
    """Formats registration outcomes into response-ready dictionaries."""

    def render_success(self, user_id, username, email):
        """Produce a success response payload."""
        return {
            "status": "success",
            "message": f"User '{username}' registered successfully.",
            "data": {
                "user_id": user_id,
                "username": username,
                "email": email,
            },
        }

    def render_error(self, message):
        """Produce an error response payload."""
        return {
            "status": "error",
            "message": message,
            "data": None,
        }

    def render_user_list(self, users_data):
        """Render a list of users (each as a dict) for presentation."""
        return {
            "status": "success",
            "message": f"{len(users_data)} user(s) found.",
            "data": users_data,
        }