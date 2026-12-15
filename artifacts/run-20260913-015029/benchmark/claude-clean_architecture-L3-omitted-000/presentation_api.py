"""Presentation layer: entry points that adapt external requests
(e.g. HTTP, CLI) into calls against the application layer, and adapt
application-layer results back into external representations.

This module wires together concrete infrastructure implementations
and the application service, playing the role of a composition root /
controller.
"""

from domain_entity import DomainError
from application_service import UserRegistrationService, RegisterUserRequest
from infrastructure_store import InMemoryUserRepository, Sha256PasswordHasher


class UserRegistrationController:
    """Presentation-layer controller exposing user registration.

    Simulates an HTTP handler: accepts a plain dict payload (as if
    parsed from a JSON request body) and returns a plain dict response
    (as if to be serialized back to JSON), translating domain errors
    into simple error payloads.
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
            response = self._service.register_user(request)
            return {
                "status": "success",
                "data": {
                    "user_id": response.user_id,
                    "username": response.username,
                    "email": response.email,
                },
            }
        except DomainError as exc:
            return {"status": "error", "message": str(exc)}


def build_controller() -> UserRegistrationController:
    """Composition root: wire infrastructure + application into a controller."""
    repository = InMemoryUserRepository()
    hasher = Sha256PasswordHasher()
    service = UserRegistrationService(user_repository=repository, password_hasher=hasher)
    return UserRegistrationController(service)


def main() -> None:
    """Demonstrate the registration flow end to end."""
    controller = build_controller()

    result1 = controller.handle_register(
        {"username": "alice", "email": "alice@example.com", "password": "s3cret!"}
    )
    print("First registration:", result1)

    result2 = controller.handle_register(
        {"username": "alice", "email": "alice2@example.com", "password": "another1"}
    )
    print("Duplicate registration:", result2)

    result3 = controller.handle_register(
        {"username": "bo", "email": "bad-email", "password": "123"}
    )
    print("Invalid registration:", result3)


if __name__ == "__main__":
    main()