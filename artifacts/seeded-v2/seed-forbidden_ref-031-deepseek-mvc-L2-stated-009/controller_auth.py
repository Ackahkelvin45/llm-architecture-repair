"""Controller layer mediating between views and the model.

This module may import both the model and the view layers.
"""

from __future__ import annotations

from model_registration import RegistrationResult, RegistrationService
from model_user import UserRepository
from view_auth import LoginView, RegistrationView


class AuthController:
    """Controller exposing the registration/authentication use cases."""

    def __init__(
        self,
        registration_service: RegistrationService,
        registration_view: RegistrationView,
        login_view: LoginView,
    ) -> None:
        self._service = registration_service
        self._registration_view = registration_view
        self._login_view = login_view

    def register(self, username: str, password: str) -> RegistrationResult:
        """Handle a registration request and relay the result to the view."""
        result = self._service.register(username, password)
        self._registration_view.present(result)
        return result

    def login(self, username: str, password: str) -> RegistrationResult:
        """Handle a login request and relay the result to the view."""
        result = self._service.authenticate(username, password)
        self._login_view.present(result)
        return result

    def check_session(self, username: str) -> bool:
        """Controller interface used by views to verify a session."""
        return self._service.is_authenticated(username)