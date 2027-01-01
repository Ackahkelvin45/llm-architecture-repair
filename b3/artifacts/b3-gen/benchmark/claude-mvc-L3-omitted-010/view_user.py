"""View layer: formats data produced by the controller into response
payloads suitable for an API client (plain dictionaries here, but the
same class could render templates or JSON strings).
"""


class UserView:
    """Renders success and error responses for user registration."""

    def render_success(self, user):
        """Build a success response payload from a User entity."""
        return {
            "status": "success",
            "data": user.to_dict(),
            "message": f"User '{user.username}' registered successfully",
        }

    def render_error(self, message, status_code=400):
        """Build an error response payload from an error message."""
        return {
            "status": "error",
            "status_code": status_code,
            "message": message,
        }