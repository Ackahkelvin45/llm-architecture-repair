"""Presentation layer: a transport-agnostic API facade for registration.

This module exposes a simple class that mimics a web controller: it accepts
a plain dict-based "request", invokes the application service, and returns a
plain dict-based "response". It depends on the application layer (and the
domain layer for exception types) but never on infrastructure, so it could
be reused behind an HTTP framework, CLI, or test harness without change.
"""

from domain_entity import DomainError
from application_service import RegistrationService, DuplicateUserError


class RegistrationAPI:
    """Presentation-layer entry point for the "register user" feature.

    Translates raw request dictionaries into calls against the
    RegistrationService and translates domain/application errors into
    structured response dictionaries suitable for serialization.
    """

    def __init__(self, registration_service: RegistrationService):
        self._registration_service = registration_service

    def handle_register(self, request: dict) -> dict:
        """Handle a registration request and return a response dict.

        Expected request keys: 'username', 'email', 'password'.
        """
        username = request.get("username", "")
        email = request.get("email", "")
        password = request.get("password", "")

        try:
            user = self._registration_service.register_user(username, email, password)
        except DuplicateUserError as exc:
            return {"status": 409, "error": str(exc)}
        except DomainError as exc:
            return {"status": 400, "error": str(exc)}

        return {
            "status": 201,
            "data": {
                "id": user.id,
                "username": user.username,
                "email": user.email.value,
            },
        }