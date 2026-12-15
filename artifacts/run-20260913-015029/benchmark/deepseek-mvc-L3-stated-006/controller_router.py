"""Controller entry point exposing the controller interface.

This module is part of the controller layer and may import model modules.
"""

from controller_auth import AuthService
from model_repository import UserRepository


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