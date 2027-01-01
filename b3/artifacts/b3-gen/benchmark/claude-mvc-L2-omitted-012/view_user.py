"""View layer: formats model/controller outcomes into response-ready structures."""


class UserView:
    """Transforms domain data and errors into presentation-ready dictionaries."""

    def render_success(self, user):
        """Build a success payload for a single user."""
        return {
            "status": "success",
            "data": user.to_dict(),
        }

    def render_user_list(self, users):
        """Build a success payload for a collection of users."""
        return {
            "status": "success",
            "data": [user.to_dict() for user in users],
        }

    def render_error(self, message, code="error"):
        """Build an error payload with a machine-readable code and message."""
        return {
            "status": "error",
            "code": code,
            "message": message,
        }