"""Presentation layer: HTTP-flavoured entry point for user registration.

This module only translates requests into application-layer calls and
renders responses. It knows nothing about persistence or business rules.
"""

from application_service import RegistrationService
from domain_entity import RegistrationError


class RegistrationController:
    """Adapts registration requests to the application service."""

    def __init__(self, service: RegistrationService) -> None:
        self._service = service

    def post_register(self, payload: dict) -> tuple[int, dict]:
        """Handle a registration request and return (status_code, body)."""
        email = payload.get("email", "")
        password = payload.get("password", "")
        display_name = payload.get("display_name", "")
        try:
            user = self._service.register(
                email=email, password=password, display_name=display_name
            )
        except RegistrationError as exc:
            return 400, {"error": str(exc)}
        return 201, {
            "id": user.user_id,
            "email": user.email,
            "display_name": user.display_name,
        }