"""Presentation layer: request handling for user registration.

Depends only on the application layer. Translates raw request-like
dictionaries into calls against the application service and formats
results as plain response dictionaries. Contains no infrastructure
imports, keeping it agnostic of storage details.
"""

from domain_entity import DomainError
from application_service import UserRegistrationService


class RegistrationController:
    """Handles incoming registration requests.

    Acts as a thin adapter between an external interface (e.g. HTTP)
    and the application service, without containing business logic
    itself.
    """

    def __init__(self, registration_service: UserRegistrationService):
        self._registration_service = registration_service

    def handle_registration_request(self, payload: dict) -> dict:
        """Process a registration request payload and return a response dict."""
        name = payload.get("name", "")
        email = payload.get("email", "")
        password = payload.get("password", "")

        try:
            user = self._registration_service.register_user(name, email, password)
        except DomainError as exc:
            return {"status": "error", "message": str(exc)}

        return {
            "status": "ok",
            "user": {"name": user.name, "email": user.email},
        }