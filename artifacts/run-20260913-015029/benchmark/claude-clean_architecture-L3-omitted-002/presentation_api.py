"""Presentation layer: exposes the application use cases to the outside
world (e.g. an HTTP API or CLI).

This module depends on the application layer's service and DTOs, and
translates raw external input/output into calls against the use case,
without containing any business logic itself.
"""

from application_service import (
    RegistrationService,
    RegisterUserRequest,
    ApplicationError,
)
from infrastructure_store import InMemoryUserRepository


class UserRegistrationController:
    """Presentation-facing controller that adapts raw request payloads
    into application-layer calls and formats the responses.

    Acts as the entry point that a web framework (Flask/FastAPI/etc.)
    would delegate to; here it is framework-agnostic and simulated with
    plain dictionaries.
    """

    def __init__(self, service: RegistrationService):
        self._service = service

    def handle_register(self, payload: dict) -> dict:
        """Handle a registration request payload and return a response
        payload suitable for serialization (e.g. to JSON)."""
        try:
            request = RegisterUserRequest(
                username=payload.get("username", ""),
                email=payload.get("email", ""),
            )
            response = self._service.register_user(request)
            return {
                "status": "success",
                "data": {
                    "user_id": response.user_id,
                    "username": response.username,
                    "email": response.email,
                },
            }
        except ApplicationError as exc:
            return {"status": "error", "message": str(exc)}


def build_controller() -> UserRegistrationController:
    """Composition root helper wiring infrastructure, application and
    presentation layers together."""
    repository = InMemoryUserRepository()
    service = RegistrationService(repository)
    return UserRegistrationController(service)


if __name__ == "__main__":
    controller = build_controller()

    first_result = controller.handle_register(
        {"username": "alice", "email": "alice@example.com"}
    )
    print("First registration:", first_result)

    duplicate_result = controller.handle_register(
        {"username": "alice", "email": "alice2@example.com"}
    )
    print("Duplicate username:", duplicate_result)

    invalid_email_result = controller.handle_register(
        {"username": "bob", "email": "not-an-email"}
    )
    print("Invalid email:", invalid_email_result)