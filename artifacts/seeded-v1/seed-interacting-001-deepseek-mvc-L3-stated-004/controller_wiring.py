"""Composition root wiring models, service, controller and view together."""

from model_user import UserRepository
from model_session import SessionStore
from model_service import AuthService
from controller_auth import AuthController
from view_auth import AuthView


def build_view() -> AuthView:
    """Construct a fully wired AuthView instance."""
    users = UserRepository()
    sessions = SessionStore()
    service = AuthService(users, sessions)
    controller = AuthController(service)
    return AuthView(controller)