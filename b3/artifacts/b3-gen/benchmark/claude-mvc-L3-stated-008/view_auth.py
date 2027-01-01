from abc import ABC, abstractmethod


class SessionChecker(ABC):
    """Interface the view relies on to verify authentication state
    without importing the controller layer directly. The controller
    layer provides a concrete implementation at composition time.
    """

    @abstractmethod
    def is_authenticated(self, token):
        raise NotImplementedError


class AuthView:
    """Presents registration, login and protected-resource results to
    the end user.

    properties: authenticated
    """

    def __init__(self, session_checker: SessionChecker):
        self.session_checker = session_checker
        self.authenticated = False

    def render_register_success(self, username):
        return f"User '{username}' registered successfully."

    def render_register_failure(self, message):
        return f"Registration failed: {message}"

    def render_login_success(self, token):
        self.authenticated = self.session_checker.is_authenticated(token)
        return f"Login successful. Authenticated={self.authenticated}"

    def render_login_failure(self, message):
        self.authenticated = False
        return f"Login failed: {message}"

    def render_protected_resource(self, token):
        if self.session_checker.is_authenticated(token):
            return "Welcome to the protected resource."
        return "Access denied: please log in."