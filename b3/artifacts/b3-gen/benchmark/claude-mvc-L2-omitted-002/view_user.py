"""View layer: formats data structures returned to API clients."""


class UserView:
    """Renders User-related data into response-ready dictionaries."""

    def render_user(self, user):
        """Render a single successful user registration response."""
        return {
            "status": "success",
            "data": user.to_dict(),
        }

    def render_user_list(self, users):
        """Render a list of users as a successful response."""
        return {
            "status": "success",
            "data": [user.to_dict() for user in users],
        }

    def render_error(self, message, code=400):
        """Render an error response with a message and HTTP-like status code."""
        return {
            "status": "error",
            "code": code,
            "message": message,
        }

    def render_not_found(self, identifier):
        """Render a not-found error response for a missing user."""
        return self.render_error(f"User '{identifier}' was not found.", code=404)