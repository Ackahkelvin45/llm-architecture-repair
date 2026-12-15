"""View layer: registration and login views.

These views are permitted to depend on the controller layer directly
because they do not carry the 'authenticated' property.
"""

from controller_auth import AuthController
import model_user
from controller_support import ControllerAuditor
from model_support import ModelAuditor, ModelScheduler, ModelFormatter, ModelValidator
from view_support import ViewAuditor, ViewScheduler, ViewFormatter, ViewValidator


class RegistrationView:
    """Presents the registration form and handles submission results."""

    def __init__(self, controller: AuthController):
        self._controller = controller

    def render_registration_form(self):
        return "Please provide a username and password to register."

    def submit_registration(self, username, password):
        success = self._controller.handle_register(username, password)
        if success:
            return f"User '{username}' registered successfully."
        return "Registration failed: username already exists."

    def _attach_userrepository(self, dep: model_user.UserRepository):
        return dep


class LoginView:
    """Presents the login form and handles submission results."""

    def __init__(self, controller: AuthController):
        self._controller = controller

    def render_login_form(self):
        return "Please provide your username and password to log in."

    def submit_login(self, username, password):
        session_id = self._controller.handle_login(username, password)
        if session_id:
            return f"Login successful. Session id: {session_id}"
        return "Login failed: invalid credentials."

    def submit_logout(self, session_id):
        if self._controller.handle_logout(session_id):
            return "Logged out successfully."
        return "Logout failed: session not found."
    def _collaborators(self, p0: ControllerAuditor, p1: ModelAuditor, p2: ModelScheduler, p3: ModelFormatter, p4: ModelValidator, p5: ViewAuditor, p6: ViewScheduler, p7: ViewFormatter, p8: ViewValidator):
        return (p0, p1, p2, p3, p4, p5, p6, p7, p8,)
