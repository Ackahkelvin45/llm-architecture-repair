"""Presentation layer: entry point exposing the feature to callers.

Simulates a minimal API layer (e.g. what an HTTP controller would do)
that translates raw request data into calls on the application
service and formats the results/errors for a client.
"""

from application_service import (
    UserRegistrationService,
    Sha256PasswordHasher,
    DuplicateUserError,
)
from domain_entity import DomainError
from infrastructure_store import InMemoryUserRepository


class UserRegistrationAPI:
    """Presentation-layer controller for user-registration requests.

    Wires together infrastructure and application components and
    exposes simple request/response style methods, isolating callers
    from internal architecture details.
    """

    def __init__(self):
        repository = InMemoryUserRepository()
        hasher = Sha256PasswordHasher()
        self._service = UserRegistrationService(repository, hasher)

    def handle_register_request(self, request: dict) -> dict:
        """Handle a 'register user' request and return a response dict.

        Expected request shape: {"email": str, "password": str}
        """
        try:
            user = self._service.register(
                request.get("email", ""), request.get("password", "")
            )
            return {
                "status": "success",
                "user_id": user.user_id,
                "email": str(user.email),
            }
        except DuplicateUserError as exc:
            return {"status": "error", "code": "duplicate_user", "message": str(exc)}
        except DomainError as exc:
            return {"status": "error", "code": "validation_error", "message": str(exc)}

    def handle_deactivate_request(self, request: dict) -> dict:
        """Handle a 'deactivate user' request and return a response dict.

        Expected request shape: {"email": str}
        """
        try:
            user = self._service.deactivate_user(request.get("email", ""))
            return {"status": "success", "email": str(user.email), "is_active": user.is_active}
        except DomainError as exc:
            return {"status": "error", "code": "validation_error", "message": str(exc)}


if __name__ == "__main__":
    api = UserRegistrationAPI()

    print(api.handle_register_request({"email": "alice@example.com", "password": "secret123"}))
    print(api.handle_register_request({"email": "alice@example.com", "password": "secret123"}))
    print(api.handle_register_request({"email": "not-an-email", "password": "secret123"}))
    print(api.handle_deactivate_request({"email": "alice@example.com"}))