"""View layer: renders authentication results to a console client.

This view holds the 'authenticated' property but never imports the
controller layer directly; all session checks flow through the
controller interface object passed into it.
"""


class ConsoleAuthView:
    """Renders auth outcomes and reports session state.

    properties: authenticated
    """

    def __init__(self, controller) -> None:
        self._controller = controller
        self._authenticated = False

    @property
    def authenticated(self) -> bool:
        """View-cached flag, refreshed only via the controller interface."""
        return self._authenticated

    def refresh_session_state(self) -> None:
        """Ask the controller interface whether a session is active."""
        self._authenticated = bool(self._controller.is_authenticated())

    def render_login(self, email: str, password: str) -> str:
        """Submit login credentials and render the outcome."""
        result = self._controller.login(email, password)
        self.refresh_session_state()
        if result["ok"]:
            return f"Logged in as {email}. Session token: {result['token']}"
        return f"Login failed: {result['error']}"

    def render_register(self, email: str, password: str) -> str:
        """Submit a registration request and render the outcome."""
        result = self._controller.register(email, password)
        if result["ok"]:
            return f"Registered {result['email']} with id {result['user_id']}"
        return f"Registration failed: {result['error']}"

    def render_logout(self) -> str:
        """Submit a logout request and render the outcome."""
        self._controller.logout()
        self.refresh_session_state()
        return "Logged out."