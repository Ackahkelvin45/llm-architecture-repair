"""View layer: responsible for formatting model data into
human-readable output. Contains no business logic, only
presentation formatting."""


class RegistrationView:
    """Renders registration outcomes and user listings into readable text."""

    def render_success(self, user):
        """Format a success message for a newly registered user."""
        return f"Success: user '{user.username}' registered with id {user.user_id}."

    def render_error(self, error_message):
        """Format an error message."""
        return f"Error: {error_message}"

    def render_user_list(self, users):
        """Format a list of users for display."""
        if not users:
            return "No users registered yet."
        lines = [f"- {u.username} ({u.email})" for u in users]
        return "Registered users:\n" + "\n".join(lines)