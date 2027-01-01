from controller_interface import SessionChecker


class AuthView:
    """
    Renders registration/login outcomes for the end user and checks
    the current authentication state solely through the SessionChecker
    interface, never touching a concrete controller class directly.

    properties: authenticated
    """
    def __init__(self, session_checker: SessionChecker):
        self._session_checker = session_checker

    def render_register(self, controller_response):
        if controller_response["status"] == "ok":
            return f"Welcome, {controller_response['username']}! Registration successful."
        return f"Registration failed: {controller_response['message']}"

    def render_login(self, controller_response):
        if controller_response["status"] == "ok":
            return f"Login successful. Token: {controller_response['token']}"
        return f"Login failed: {controller_response['message']}"

    def render_protected_page(self, token):
        if self._session_checker.is_authenticated(token):
            return "Access granted to protected resource."
        return "Access denied: please log in."