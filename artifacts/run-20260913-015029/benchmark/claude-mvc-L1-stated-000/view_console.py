"""Presentation layer: formats data for display without any knowledge of the domain model."""


class RegistrationView:
    """Formats registration results and errors into user-facing messages.

    This view operates only on plain dictionaries and primitive values so
    that it has no dependency on the model layer.
    """

    def render_success(self, user_data: dict) -> str:
        """Render a success message for a newly registered user."""
        username = user_data.get("username", "unknown")
        user_id = user_data.get("user_id", "?")
        return f"[OK] User '{username}' registered successfully with id={user_id}."

    def render_error(self, message: str) -> str:
        """Render an error message."""
        return f"[ERROR] Registration failed: {message}"

    def render_user_list(self, users: list) -> str:
        """Render a simple listing of user dictionaries."""
        if not users:
            return "No users registered yet."
        lines = [f"- {u['username']} <{u['email']}> (id={u['user_id']})" for u in users]
        return "Registered users:\n" + "\n".join(lines)