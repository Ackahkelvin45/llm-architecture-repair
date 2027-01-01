"""Presentation layer: a minimal request/response API plus composition root.

Translates raw dict-like "HTTP" requests into application DTOs, invokes the
use case service, and converts results/errors back into response dicts.
Also wires together the concrete dependencies (composition root).
"""

from domain_entity import DomainError
from application_service import (
    UserRegistrationService,
    RegistrationRequest,
)
from infrastructure_store import InMemoryUserRepository, Sha256PasswordHasher


class RegistrationController:
    """Presentation-layer controller exposing registration as a plain API."""

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register(self, payload: dict) -> dict:
        """Handle a raw registration request and return a response dict."""
        try:
            request = RegistrationRequest(
                username=payload.get("username", ""),
                email=payload.get("email", ""),
                password=payload.get("password", ""),
            )
            result = self._service.register(request)
            return {
                "status": "success",
                "data": {
                    "user_id": result.user_id,
                    "username": result.username,
                    "email": result.email,
                },
            }
        except DomainError as exc:
            return {"status": "error", "message": str(exc)}


def create_app() -> RegistrationController:
    """Composition root: wire infrastructure, application, and presentation layers."""
    repository = InMemoryUserRepository()
    hasher = Sha256PasswordHasher()
    service = UserRegistrationService(repository=repository, hasher=hasher)
    controller = RegistrationController(service=service)
    return controller


if __name__ == "__main__":
    app = create_app()

    response1 = app.handle_register({
        "username": "alice",
        "email": "alice@example.com",
        "password": "secret123",
    })
    print(response1)

    response2 = app.handle_register({
        "username": "alice_dup",
        "email": "alice@example.com",
        "password": "another123",
    })
    print(response2)

    response3 = app.handle_register({
        "username": "bob",
        "email": "not-an-email",
        "password": "short",
    })
    print(response3)