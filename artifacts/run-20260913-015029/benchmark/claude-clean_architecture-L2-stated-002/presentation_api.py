"""Presentation layer: request/response handling for registration.

Depends only on the application layer's service and domain types for
data shaping; never touches infrastructure directly.
"""

from application_service import RegistrationService
from domain_entity import DuplicateUserError


class RegistrationController:
    """Handles incoming registration requests and formats responses.

    Acts as the boundary between an external transport (HTTP/CLI/etc.)
    and the application use case.
    """

    def __init__(self, registration_service: RegistrationService):
        self._registration_service = registration_service

    def handle_register_request(self, payload: dict) -> dict:
        """Processes a registration request payload and returns a response dict."""
        email = payload.get("email", "")
        name = payload.get("name", "")

        try:
            user = self._registration_service.register_user(email, name)
        except DuplicateUserError as exc:
            return {"status": "error", "message": str(exc)}
        except ValueError as exc:
            return {"status": "error", "message": str(exc)}

        return {
            "status": "ok",
            "user": {"email": user.email, "name": user.name},
        }