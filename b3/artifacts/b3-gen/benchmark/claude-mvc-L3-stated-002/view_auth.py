"""View layer module for rendering authentication related responses.

Defines an abstract SessionChecker interface so that the view can verify
authentication state without ever importing the controller module
directly, satisfying the MVC layering constraint.
"""

from abc import ABC, abstractmethod


class SessionChecker(ABC):
    """Abstract interface implemented by the controller layer.

    The view depends only on this abstraction rather than on any concrete
    controller class, keeping the view decoupled from the controller
    module.
    """

    @abstractmethod
    def is_authenticated(self, session_token):
        raise NotImplementedError


class AuthView:
    """Renders textual responses for registration, login and protected
    resources.

    properties: authenticated
    """

    def __init__(self, session_checker: SessionChecker):
        self.session_checker = session_checker
        self.authenticated = False

    def render_register_result(self, success, username):
        if success:
            return f"User '{username}' registered successfully."
        return f"Registration failed for '{username}'."

    def render_login_result(self, success, username, session_token=None):
        self.authenticated = bool(
            success and session_token
            and self.session_checker.is_authenticated(session_token)
        )
        if self.authenticated:
            return f"Welcome back, {username}!"
        return "Login failed."

    def render_protected_page(self, session_token):
        self.authenticated = self.session_checker.is_authenticated(session_token)
        if self.authenticated:
            return "Secret dashboard content."
        return "Access denied. Please log in."