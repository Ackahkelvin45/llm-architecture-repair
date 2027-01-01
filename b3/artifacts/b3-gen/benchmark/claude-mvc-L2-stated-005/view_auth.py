from controller_interface import AuthControllerInterface


class AuthView:
    """Presents authentication outcomes to an end user.

    properties: authenticated
    """

    def __init__(self, controller: AuthControllerInterface):
        self._controller = controller
        self._session_token = None

    @property
    def authenticated(self):
        if self._session_token is None:
            return False
        return self._controller.is_authenticated(self._session_token)

    def render_register_form_result(self, username, password):
        result = self._controller.register(username, password)
        if result["status"] == "ok":
            return f"Registration successful for {result['username']}"
        return f"Registration failed: {result.get('message')}"

    def render_login_result(self, username, password):
        result = self._controller.login(username, password)
        if result["status"] == "ok":
            self._session_token = result["token"]
            return "Login successful"
        return f"Login failed: {result.get('message')}"

    def render_dashboard(self):
        if self.authenticated:
            return "Welcome to your dashboard"
        return "Access denied: please log in"