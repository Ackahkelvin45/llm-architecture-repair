"""Presentation layer: request handling and composition root.

Exposes a minimal controller that simulates an HTTP-style interface for
the registration use case, and wires the concrete dependencies together.
"""

from application_service import UserRegistrationService, PasswordHasher
from infrastructure_store import InMemoryUserRepository


class RegistrationController:
    """Translates raw request payloads into use-case calls and responses."""

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register(self, request: dict) -> dict:
        """Handle a registration request dict and return a response dict."""
        username = request.get("username", "")
        email = request.get("email", "")
        password = request.get("password", "")

        result = self._service.register_user(username, email, password)

        if result.success:
            return {"status": 201, "body": {"user_id": result.user_id}}
        return {"status": 400, "body": {"error": result.error}}


def create_app() -> RegistrationController:
    """Composition root: wire infrastructure, application and presentation."""
    repository = InMemoryUserRepository()
    hasher = PasswordHasher()
    service = UserRegistrationService(repository, hasher)
    controller = RegistrationController(service)
    return controller


if __name__ == "__main__":
    app = create_app()

    requests = [
        {"username": "alice", "email": "alice@example.com", "password": "secret1"},
        {"username": "alice2", "email": "alice@example.com", "password": "secret2"},
        {"username": "bob", "email": "not-an-email", "password": "secret3"},
    ]

    for req in requests:
        response = app.handle_register(req)
        print(req, "->", response)