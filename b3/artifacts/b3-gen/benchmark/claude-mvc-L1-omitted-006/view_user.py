"""View layer: formats data returned to clients."""


class UserView:
    """Renders User-related data into response-ready dictionaries."""

    def render_success(self, user):
        """Build a success payload for a newly registered user."""
        return {
            "status": "success",
            "data": user.to_dict(),
        }

    def render_error(self, message):
        """Build an error payload with a human-readable message."""
        return {
            "status": "error",
            "message": message,
        }

    def render_user_lookup(self, user):
        """Build a payload representing a single user lookup result."""
        if user is None:
            return self.render_error("User not found")
        return {
            "status": "success",
            "data": user.to_dict(),
        }