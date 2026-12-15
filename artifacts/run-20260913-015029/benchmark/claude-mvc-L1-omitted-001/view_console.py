"""View layer: responsible for formatting output and collecting raw input."""


class RegistrationView:
    """Handles presentation concerns for the user registration feature.

    This class knows nothing about business rules; it only formats
    messages and (optionally) reads raw input from a caller-supplied
    source, keeping it decoupled from any particular I/O mechanism.
    """

    def show_success(self, username: str) -> str:
        """Return a success message for a newly registered user."""
        message = f"[SUCCESS] User '{username}' registered successfully."
        print(message)
        return message

    def show_error(self, error_message: str) -> str:
        """Return an error message describing why registration failed."""
        message = f"[ERROR] {error_message}"
        print(message)
        return message

    def show_user_list(self, users) -> str:
        """Return a formatted listing of all registered users."""
        if not users:
            message = "No users registered yet."
        else:
            lines = [f" - {u.username} <{u.email}>" for u in users]
            message = "Registered users:\n" + "\n".join(lines)
        print(message)
        return message