"""Controller layer module coordinating requests between the view and the
business logic (model) layer.
"""

import uuid

from model_auth_service import AuthenticationService
from view_auth import AuthView, SessionChecker


class AuthController(SessionChecker):
    """Handles incoming requests for registration, login and protected
    resource access, and implements SessionChecker so the view can check
    authentication state through this controller interface.

    properties: service
    """

    def __init__(self, service=None):
        self.service = service or AuthenticationService()
        self.sessions = {}
        self.view = AuthView(self)

    def handle_register(self, username, password):
        try:
            self.service.register(username, password)
            return self.view.render_register_result(True, username)
        except ValueError:
            return self.view.render_register_result(False, username)

    def handle_login(self, username, password):
        success = self.service.authenticate(username, password)
        token = None
        if success:
            token = str(uuid.uuid4())
            self.sessions[token] = username
        return self.view.render_login_result(success, username, token)

    def handle_protected_request(self, session_token):
        return self.view.render_protected_page(session_token)

    def is_authenticated(self, session_token):
        return session_token in self.sessions