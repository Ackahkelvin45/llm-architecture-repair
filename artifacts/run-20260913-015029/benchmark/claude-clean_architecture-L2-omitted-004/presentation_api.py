"""Presentation layer: entry point exposing the use case to the outside world.

Simulates a thin HTTP-style controller that translates raw request
dictionaries into application DTOs, invokes the application service,
and formats responses/errors for a client. Wires up infrastructure
adapters to satisfy the application layer's ports.
"""

from application_service import (
    UserRegistrationService,
    RegistrationRequest,
    UserAlreadyExistsError,
)
from infrastructure_store import InMemoryUserRepository, Sha256PasswordHasher
from domain_entity import DomainError


class UserRegistrationAPI:
    """Presentation-layer controller for the user registration endpoint.

    Mimics a web framework view function: accepts a plain dict payload
    and returns a plain dict response with an HTTP-like status code.
    """

    def __init__(self, service: UserRegistrationService = None):
        if service is None:
            repository = InMemoryUserRepository()
            hasher = Sha256PasswordHasher()
            service = UserRegistrationService(repository=repository, hasher=hasher)
        self._service = service

    def handle_register(self, payload: dict) -> dict:
        """Handles a registration request payload, e.g. from an HTTP POST body."""
        try:
            request = RegistrationRequest(
                username=payload.get("username"),
                email=payload.get("email"),
                password=payload.get("password"),
            )
            response = self._service.register_user(request)
            return {
                "status": 201,
                "data": {
                    "user_id": response.user_id,
                    "username": response.username,
                    "email": response.email,
                },
            }
        except UserAlreadyExistsError as exc:
            return {"status": 409, "error": str(exc)}
        except DomainError as exc:
            return {"status": 400, "error": str(exc)}


if __name__ == "__main__":
    api = UserRegistrationAPI()

    result = api.handle_register(
        {"username": "alice", "email": "alice@example.com", "password": "supersecret"}
    )
    print(result)

    duplicate_result = api.handle_register(
        {"username": "alice", "email": "alice@example.com", "password": "supersecret"}
    )
    print(duplicate_result)

    invalid_result = api.handle_register(
        {"username": "bob", "email": "not-an-email", "password": "supersecret"}
    )
    print(invalid_result)