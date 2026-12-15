"""Composition root wiring repository, service, controller and view."""

from model_auth_service import AuthService
from model_repository import UserRepository
from controller_auth_controller import AuthController
from view_auth_view import AuthView


def build_application() -> AuthView:
    """Assemble and return a fully wired authentication view."""
    repository = UserRepository()
    service = AuthService(repository)
    controller = AuthController(service)
    return AuthView(controller)