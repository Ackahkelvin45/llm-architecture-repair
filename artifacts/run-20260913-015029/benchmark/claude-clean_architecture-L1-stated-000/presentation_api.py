"""Presentation layer: a minimal request/response controller.

Depends only on the application layer's public interface (service and
DTOs) plus domain exceptions for error translation. It must not import
infrastructure directly, per the architectural constraints.
"""

from application_service import (
    UserRegistrationService,
    RegistrationRequest,
    create_default_registration_service,
)
from domain_entity import InvalidEmailError, InvalidPasswordError
from domain_repository import DuplicateUserError


class RegistrationController:
    """Presentation-layer controller exposing user registration.

    Translates simple dict-based "HTTP-like" requests into application
    use-case calls and formats the results as response dictionaries.
    """

    def __init__(self, service: UserRegistrationService = None):
        self._service = service or create_default_registration_service()

    def handle_register(self, payload: dict) -> dict:
        """Handle a registration request payload.

        Expected payload keys: 'email', 'password'.
        Returns a response dict with 'status' and either 'data' or
        'error'.
        """
        request = RegistrationRequest(
            email=payload.get("email", ""),
            plain_password=payload.get("password", ""),
        )

        try:
            result = self._service.register(request)
        except (InvalidEmailError, InvalidPasswordError) as exc:
            return {"status": 400, "error": str(exc)}
        except DuplicateUserError as exc:
            return {"status": 409, "error": str(exc)}

        return {
            "status": 201,
            "data": {"user_id": result.user_id, "email": result.email},
        }


if __name__ == "__main__":
    controller = RegistrationController()

    print(controller.handle_register(
        {"email": "user@example.com", "password": "supersecret"}
    ))
    print(controller.handle_register(
        {"email": "user@example.com", "password": "supersecret"}
    ))
    print(controller.handle_register(
        {"email": "not-an-email", "password": "supersecret"}
    ))