"""Controller layer: concrete controller mediating view and service."""

from controller_interface import AuthenticationPort
from controller_service import AuthService


class AuthController(AuthenticationPort):
    """Mediates requests from the view to the authentication service.

    properties: none
    """

    def __init__(self, service: AuthService):
        self._service = service

    def register(self, username, password):
        return self._service.register(username, password)

    def login(self, username, password):
        return self._service.login(username, password)

    def is_authenticated(self, session_token):
        return self._service.is_authenticated(session_token)