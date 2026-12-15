"""Presentation layer: a minimal API controller for user registration."""

from application_service import (
    UserRegistrationService,
    RegisterUserRequest,
    UserAlreadyExistsError,
)
from domain_entity import DomainError
from infrastructure_repository import InMemoryUserRepository
from infrastructure_security import Sha256PasswordHasher


class RegistrationController:
    """Presentation-layer controller exposing the registration endpoint.

    Translates raw request payloads (e.g. from an HTTP framework) into
    application-layer requests, and translates application results or
    errors back into simple response dictionaries suitable for JSON
    serialization.
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register_request(self, payload: dict) -> dict:
        """Handle an incoming registration request payload.

        Args:
            payload: dict expected to contain 'email' and 'password'.

        Returns:
            A dict describing the HTTP-like response (status + body).
        """
        email = payload.get("email", "")
        password = payload.get("password", "")

        request = RegisterUserRequest(email=email, password=password)

        try:
            response = self._service.register(request)
        except UserAlreadyExistsError as exc:
            return {"status": 409, "body": {"error": str(exc)}}
        except DomainError as exc:
            return {"status": 400, "body": {"error": str(exc)}}

        return {
            "status": 201,
            "body": {"user_id": response.user_id, "email": response.email},
        }


def build_default_controller() -> RegistrationController:
    """Wire up default infrastructure and application dependencies."""
    repository = InMemoryUserRepository()
    hasher = Sha256PasswordHasher()
    service = UserRegistrationService(repository=repository, hasher=hasher)
    return RegistrationController(service=service)


if __name__ == "__main__":
    controller = build_default_controller()

    first = controller.handle_register_request(
        {"email": "alice@example.com", "password": "s3cret"}
    )
    print(first)

    duplicate = controller.handle_register_request(
        {"email": "alice@example.com", "password": "another"}
    )
    print(duplicate)

    invalid = controller.handle_register_request(
        {"email": "not-an-email", "password": "s3cret"}
    )
    print(invalid)