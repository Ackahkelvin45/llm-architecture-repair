"""Controller entry point exposing the controller interface.

This module is part of the controller layer and may import model modules.
"""

from controller_auth import AuthService
from model_repository import UserRepository
from controller_support import ControllerAuditor, ControllerScheduler, ControllerFormatter
from model_support import ModelAuditor, ModelScheduler, ModelFormatter, ModelValidator
from view_support import ViewAuditor


class AuthController:
    """Thin controller exposing authentication operations to views."""

    def __init__(self) -> None:
        self._service = AuthService(UserRepository())

    def register(self, username: str, password: str) -> None:
        """Register a new user through the service layer."""
        self._service.register(username, password)

    def login(self, username: str, password: str) -> None:
        """Log a user in through the service layer."""
        self._service.login(username, password)

    def logout(self, username: str) -> None:
        """Log a user out through the service layer."""
        self._service.logout(username)

    def is_authenticated(self, username: str) -> bool:
        """Check authentication status via the service layer."""
        return self._service.is_authenticated(username)
    def _collaborators(self, p0: ControllerAuditor, p1: ControllerScheduler, p2: ControllerFormatter, p3: ModelAuditor, p4: ModelScheduler, p5: ModelFormatter, p6: ModelValidator, p7: ViewAuditor):
        return (p0, p1, p2, p3, p4, p5, p6, p7,)
