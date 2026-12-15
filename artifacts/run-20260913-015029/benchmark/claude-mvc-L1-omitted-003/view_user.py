"""Presentation module.

Formats data produced by controllers/services into plain dictionaries
suitable for a JSON API response. This is the *View* layer of MVC.
"""


class UserView:
    """Renders user-related responses in a consistent shape."""

    @staticmethod
    def render_success(user_dict: dict) -> dict:
        """Render a successful registration response."""
        return {
            "status": "success",
            "data": user_dict,
        }

    @staticmethod
    def render_error(message: str, errors=None) -> dict:
        """Render an error response, optionally with a list of details."""
        return {
            "status": "error",
            "message": message,
            "errors": errors or [],
        }