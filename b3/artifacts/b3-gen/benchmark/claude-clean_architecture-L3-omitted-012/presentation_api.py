"""Presentation layer: request/response handling and composition root.

Exposes a small controller class that translates plain dict requests
(as might come from an HTTP framework) into application-layer DTOs,
and a factory function wiring all concrete dependencies together.
"""

from domain_entity import DomainError, DuplicateEmailError, InvalidEmailError
from application_service import (
    RegistrationService,
    RegisterUserRequest,
)
from infrastructure_store import InMemoryUserRepository, Sha256PasswordHasher


class RegistrationController:
    """Presentation-layer controller for the user registration endpoint.

    Adapts external input (e.g. parsed JSON) to application DTOs and
    converts domain/application errors into a simple response format.
    """

    def __init__(self, registration_service: RegistrationService):
        self._registration_service = registration_service

    def handle_register(self, payload: dict) -> dict:
        """Handle a registration request given a raw dict payload.

        Returns a dict suitable for serialization as an HTTP response.
        """
        try:
            request = RegisterUserRequest(
                email=payload.get("email", ""),
                password=payload.get("password", ""),
            )
            result = self._registration_service.register(request)
            return {
                "status": 201,
                "body": {"user_id": result.user_id, "email": result.email},
            }
        except DuplicateEmailError as exc:
            return {"status": 409, "body": {"error": str(exc)}}
        except InvalidEmailError as exc:
            return {"status": 422, "body": {"error": str(exc)}}
        except DomainError as exc:
            return {"status": 400, "body": {"error": str(exc)}}


def create_app() -> RegistrationController:
    """Composition root: wire infrastructure, application and presentation.

    Returns a ready-to-use RegistrationController with all concrete
    dependencies injected.
    """
    repository = InMemoryUserRepository()
    hasher = Sha256PasswordHasher()
    service = RegistrationService(repository=repository, hasher=hasher)
    return RegistrationController(registration_service=service)


if __name__ == "__main__":
    controller = create_app()

    print(controller.handle_register({"email": "alice@example.com", "password": "secret123"}))
    print(controller.handle_register({"email": "alice@example.com", "password": "anotherpass"}))
    print(controller.handle_register({"email": "not-an-email", "password": "secret123"}))
    print(controller.handle_register({"email": "bob@example.com", "password": "123"}))