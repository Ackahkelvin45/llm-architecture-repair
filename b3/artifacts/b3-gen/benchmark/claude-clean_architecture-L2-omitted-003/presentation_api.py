"""Presentation layer: request handling and composition root."""

from application_service import (
    UserRegistrationService,
    RegisterUserRequest,
    ApplicationError,
)
from infrastructure_store import InMemoryUserRepository, Sha256PasswordHasher


class UserRegistrationController:
    """Presentation-layer controller that adapts raw requests to the use case.

    It translates plain dict "HTTP-like" payloads into application DTOs
    and converts results/errors into response dicts with status codes.
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register(self, payload: dict) -> dict:
        """Handle a registration request payload and return a response dict."""
        try:
            request = RegisterUserRequest(
                username=payload.get("username", ""),
                email=payload.get("email", ""),
                password=payload.get("password", ""),
            )
            result = self._service.register(request)
            return {
                "status": 201,
                "body": {
                    "user_id": result.user_id,
                    "username": result.username,
                    "email": result.email,
                },
            }
        except ApplicationError as exc:
            return {"status": 400, "body": {"error": str(exc)}}
        except Exception as exc:  # pragma: no cover - defensive fallback
            return {"status": 500, "body": {"error": f"Internal error: {exc}"}}


def create_controller() -> UserRegistrationController:
    """Composition root: wire infrastructure, application and presentation layers."""
    repository = InMemoryUserRepository()
    hasher = Sha256PasswordHasher()
    service = UserRegistrationService(repository=repository, hasher=hasher)
    return UserRegistrationController(service=service)


if __name__ == "__main__":
    controller = create_controller()

    first = controller.handle_register(
        {"username": "alice", "email": "alice@example.com", "password": "secret123"}
    )
    print("First registration:", first)

    duplicate = controller.handle_register(
        {"username": "alice", "email": "alice2@example.com", "password": "secret123"}
    )
    print("Duplicate username:", duplicate)

    invalid_email = controller.handle_register(
        {"username": "bob", "email": "not-an-email", "password": "secret123"}
    )
    print("Invalid email:", invalid_email)