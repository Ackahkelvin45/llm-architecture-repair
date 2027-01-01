"""Console-based view layer.

The view depends only on the controller layer and works exclusively with
plain data structures (dicts) that controllers return, never importing the
model layer directly.
"""

from controller_registration import RegistrationController


class ConsoleView:
    """Presents registration prompts and results to a console-like output.

    All interaction happens through plain dicts produced by the controller,
    keeping this class fully ignorant of model classes.
    """

    def __init__(self, controller: RegistrationController):
        self._controller = controller
        self._output_log = []

    def submit_registration(self, username: str, email: str, password: str) -> dict:
        """Submit a registration request through the controller and render it."""
        request = {"username": username, "email": email, "password": password}
        response = self._controller.handle_registration(request)
        self._render(response)
        return response

    def _render(self, response: dict) -> None:
        if response.get("success"):
            user = response["user"]
            message = f"Registration successful for '{user['username']}' ({user['email']})."
        else:
            message = f"Registration failed: {response.get('error')}"
        self._output_log.append(message)
        print(message)

    def get_output_log(self) -> list:
        """Return all messages rendered so far, useful for inspection/tests."""
        return list(self._output_log)