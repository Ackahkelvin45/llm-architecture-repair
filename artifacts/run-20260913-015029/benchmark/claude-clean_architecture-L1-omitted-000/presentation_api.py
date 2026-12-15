"""Presentation layer: entry point exposing the use case to the outside world.

This module simulates an HTTP/API layer. It translates raw request-like
dictionaries into calls on the application service and formats responses
and errors for the caller, without containing any business logic itself.
"""

from typing import Any, Dict

from application_service import UserAlreadyExistsError, UserRegistrationService
from domain_entity import InvalidEmailError, WeakPasswordError
from infrastructure_store import InMemoryUserRepository, Sha256PasswordHasher


class UserRegistrationAPI:
    """A thin presentation-layer facade for the user registration feature.

    Mimics what a web framework's route handler would do: accept a plain
    request payload, delegate to the application service, and translate the
    outcome (success or domain error) into a plain response payload.
    """

    def __init__(self, service: UserRegistrationService) -> None:
        self._service = service

    def handle_register_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle a registration request.

        Args:
            request: dict expected to contain 'email' and 'password' keys.

        Returns:
            A dict shaped like an HTTP response: {"status": int, "body": dict}.
        """
        email = request.get("email", "")
        password = request.get("password", "")

        try:
            result = self._service.register(email, password)
        except (InvalidEmailError, WeakPasswordError) as exc:
            return {"status": 400, "body": {"error": str(exc)}}
        except UserAlreadyExistsError as exc:
            return {"status": 409, "body": {"error": str(exc)}}

        return {
            "status": 201,
            "body": {"user_id": result.user_id, "email": result.email},
        }


def build_default_api() -> UserRegistrationAPI:
    """Wire up concrete infrastructure and application layers.

    Acts as the composition root, assembling infrastructure adapters and
    the application service, then exposing them through the presentation
    facade. This is the only place concrete infrastructure classes are
    instantiated directly.
    """
    repository = InMemoryUserRepository()
    hasher = Sha256PasswordHasher()
    service = UserRegistrationService(repository=repository, hasher=hasher)
    return UserRegistrationAPI(service=service)


if __name__ == "__main__":
    api = build_default_api()

    first_response = api.handle_register_request(
        {"email": "alice@example.com", "password": "Str0ngPass"}
    )
    print("First registration:", first_response)

    duplicate_response = api.handle_register_request(
        {"email": "alice@example.com", "password": "Str0ngPass"}
    )
    print("Duplicate registration:", duplicate_response)

    weak_password_response = api.handle_register_request(
        {"email": "bob@example.com", "password": "weak"}
    )
    print("Weak password registration:", weak_password_response)