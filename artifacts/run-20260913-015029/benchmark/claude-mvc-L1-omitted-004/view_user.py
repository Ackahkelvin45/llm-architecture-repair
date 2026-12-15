"""Presentation formatting layer for user registration responses."""


class UserView:
    """Formats data and errors into plain-dict 'responses'.

    This stands in for a real rendering layer (e.g. JSON serialization
    for an HTTP API). It keeps all presentation concerns out of the
    controller and service layers.
    """

    def render_success(self, user):
        """Build a success response payload for a registered user."""
        return {
            "status": "success",
            "data": user.to_dict(),
        }

    def render_error(self, message):
        """Build an error response payload."""
        return {
            "status": "error",
            "message": message,
        }

    def render_user_lookup(self, user):
        """Build a response payload for a user lookup, handling not-found."""
        if user is None:
            return self.render_error("User not found.")
        return {
            "status": "success",
            "data": user.to_dict(),
        }