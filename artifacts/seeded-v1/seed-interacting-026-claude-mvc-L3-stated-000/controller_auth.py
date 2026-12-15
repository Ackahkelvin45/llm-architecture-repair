"""Controller layer: mediates between views and the authentication business logic."""

from model_user import UserRepository
from model_session import SessionStore
from model_auth_service import AuthService


class AuthController:
    """
    Exposes registration/login use-cases and acts as the session-check
    interface consumed by views (including authenticated views).

    properties: auth_service
    """
    def __init__(self):
        self.auth_service = AuthService(UserRepository(), SessionStore())

    def register_user(self, username: str, password: str) -> str:
        user = self.auth_service.register(username, password)
        return user.username

    def login_user(self, username: str, password: str) -> str:
        session = self.auth_service.login(username, password)
        return session.session_id

    def is_authenticated(self, session_id: str) -> bool:
        """Session-check interface used by views without exposing model internals."""
        return self.auth_service.is_authenticated(session_id)