"""Presentation helpers for rendering registration results."""


class RegistrationView:
    """Formats service results into transport-friendly responses."""

    def render_user(self, user):
        """Render a single user entity as a response dictionary."""
        return {"status": "ok", "user": user.to_dict()}

    def render_users(self, users):
        """Render a collection of user entities as a response dictionary."""
        return {"status": "ok", "users": [u.to_dict() for u in users]}

    def render_error(self, message):
        """Render an error message as a response dictionary."""
        return {"status": "error", "message": message}