"""View layer: formats data for presentation to the client, independent of storage/logic."""


class UserView:
    """Transforms model data into response-ready dictionaries."""

    def render_user(self, user):
        """Render a single User entity as a response payload."""
        if user is None:
            return self.render_error("User not found.", status=404)
        return {
            "status": 200,
            "data": user.to_dict(),
        }

    def render_user_list(self, users):
        """Render a collection of User entities as a response payload."""
        return {
            "status": 200,
            "data": [user.to_dict() for user in users],
        }

    def render_created(self, user):
        """Render a successful creation response."""
        return {
            "status": 201,
            "data": user.to_dict(),
            "message": "User registered successfully.",
        }

    def render_error(self, message, status=400):
        """Render an error response with the given message and status code."""
        return {
            "status": status,
            "error": message,
        }