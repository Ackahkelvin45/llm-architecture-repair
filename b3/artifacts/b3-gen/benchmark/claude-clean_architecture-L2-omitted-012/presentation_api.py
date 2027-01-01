"""Presentation layer: request handling and composition root.

RegistrationController translates plain dict-like requests (as might
arrive from an HTTP framework) into application layer calls, and turns
results or errors back into plain dict responses. The module-level
factory function wires concrete infrastructure into the application
use case, keeping construction details out of the business logic.
"""

from application_service import (
    RegistrationService,
    RegistrationRequest,
    RegistrationError,
    EmailAlreadyTakenError,
)
from infrastructure_repository import (
    InMemoryUserRepository,
    Sha256PasswordHasher,
    SequentialIdGenerator,
)


class RegistrationController:
    """Adapts raw input dictionaries to the RegistrationService use case."""

    def __init__(self, service: RegistrationService):
        self._service = service

    def handle_register(self, payload: dict) -> dict:
        """Process a registration payload and return a response dict."""
        try:
            request = RegistrationRequest(
                username=payload.get("username", ""),
                email=payload.get("email", ""),
                password=payload.get("password", ""),
            )
            result = self._service.register(request)
        except EmailAlreadyTakenError as exc:
            return {"status": 409, "error": str(exc)}
        except RegistrationError as exc:
            return {"status": 400, "error": str(exc)}

        return {
            "status": 201,
            "data": {
                "user_id": result.user_id,
                "username": result.username,
                "email": result.email,
            },
        }


def compose_application() -> RegistrationController:
    """Composition root: wire infrastructure adapters into the use case."""
    repository = InMemoryUserRepository()
    hasher = Sha256PasswordHasher()
    id_generator = SequentialIdGenerator()
    service = RegistrationService(repository, hasher, id_generator)
    return RegistrationController(service)


if __name__ == "__main__":
    controller = compose_application()

    first_response = controller.handle_register(
        {"username": "alice", "email": "alice@example.com", "password": "secret123"}
    )
    print("First registration:", first_response)

    duplicate_response = controller.handle_register(
        {"username": "alice2", "email": "alice@example.com", "password": "secret123"}
    )
    print("Duplicate email:", duplicate_response)

    invalid_response = controller.handle_register(
        {"username": "bob", "email": "not-an-email", "password": "short"}
    )
    print("Invalid input:", invalid_response)