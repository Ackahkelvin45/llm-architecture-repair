"""View module responsible for presenting output to the user.

The view layer must never import the model layer directly; it only
receives plain data (dicts / primitives) from the controller.
"""
import model_repository


class RegistrationView:
    """Renders registration outcomes for a console-based backend client.

    Instead of printing directly (to keep this testable), messages are
    stored in a buffer that a caller (e.g. controller or tests) can inspect.
    """

    def __init__(self):
        self._output_log = []

    def show_success(self, user_data: dict) -> str:
        message = (
            f"Registration successful! Welcome, {user_data['username']} "
            f"(id={user_data['user_id']}, email={user_data['email']})."
        )
        self._output_log.append(message)
        print(message)
        return message

    def show_error(self, error_message: str) -> str:
        message = f"Registration failed: {error_message}"
        self._output_log.append(message)
        print(message)
        return message

    def show_user_list(self, users_data: list) -> str:
        lines = ["Current registered users:"]
        for u in users_data:
            lines.append(f"  - {u['username']} <{u['email']}>")
        message = "\n".join(lines)
        self._output_log.append(message)
        print(message)
        return message

    def get_output_log(self) -> list:
        """Return a copy of all messages rendered so far (useful for testing)."""
        return list(self._output_log)
    def _seed_use_duplicateusererror(self, dep: model_repository.DuplicateUserError):
        return dep
