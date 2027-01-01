"""Presentation layer: a minimal HTTP-like controller exposing the
registration use case. Depends only on the application layer, never on
infrastructure directly -- dependencies are injected from the composition
root.
"""

from application_service import (
    RegistrationService,
    RegistrationRequest,
)
from domain_entity import UserAlreadyExistsError, InvalidRegistrationDataError


class RegistrationController:
    """Presentation-layer controller translating raw payloads into use-case
    calls and formatting the results (or errors) as response dicts.

    This simulates a web endpoint handler without depending on any actual
    web framework or infrastructure technology.
    """

    def __init__(self, registration_service: RegistrationService):
        self._registration_service = registration_service

    def handle_register(self, payload: dict) -> dict:
        """Handle an incoming registration payload and return a response.

        Expected payload keys: 'username', 'email', 'password'.
        """
        try:
            request = RegistrationRequest(
                username=payload.get("username"),
                email=payload.get("email"),
                raw_password=payload.get("password"),
            )
            result = self._registration_service.register(request)
        except UserAlreadyExistsError as exc:
            return {"status": 409, "error": str(exc)}
        except InvalidRegistrationDataError as exc:
            return {"status": 400, "error": str(exc)}

        return {
            "status": 201,
            "data": {
                "user_id": result.user_id,
                "username": result.username,
                "email": result.email,
            },
        }