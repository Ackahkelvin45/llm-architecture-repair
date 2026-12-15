"""View layer: renders authentication results to the console.

This view carries the authenticated property and therefore never imports the
controller layer directly; it receives a controller interface via injection.
"""


class ConsoleAuthView:
    """Console-oriented view for authentication feedback.

    properties: authenticated
    """

    def __init__(self, controller_interface):
        self._controller = controller_interface

    def show_register(self, username: str, password: str) -> str:
        """Render the outcome of a registration attempt."""
        message = self._controller.handle_register(username, password)
        print(f"[view] {message}")
        return message

    def show_login(self, username: str, password: str) -> str:
        """Render the outcome of a login attempt."""
        message = self._controller.handle_login(username, password)
        print(f"[view] {message}")
        return message

    def show_logout(self) -> str:
        """Render the outcome of a logout attempt."""
        message = self._controller.handle_logout()
        print(f"[view] {message}")
        return message

    def show_session(self) -> str:
        """Render the current session state via the controller interface."""
        if self._controller.check_session():
            line = f"session: authenticated as {self._controller.session_user()}"
        else:
            line = "session: anonymous"
        print(f"[view] {line}")
        return line