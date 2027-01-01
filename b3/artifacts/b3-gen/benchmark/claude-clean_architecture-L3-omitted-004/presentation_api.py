"""Presentation layer: translates external requests into use-case calls."""

from domain_entity import DomainError
from application_service import UserRegistrationService, UserAlreadyExistsError


class RegistrationAPI:
    """Handles incoming registration requests and formats responses.

    Acts as the boundary between external callers (e.g. HTTP clients) and
    the application service layer, performing request/response shaping.
    """

    def __init__(self, registration_service: UserRegistrationService):
        self._registration_service = registration_service

    def handle_register_request(self, payload: dict) -> dict:
        """Process a registration request dict and return a response dict."""
        try:
            username = payload.get("username", "")
            email = payload.get("email", "")
            password = payload.get("password", "")

            user = self._registration_service.register(username, email, password)

            return {
                "status": "success",
                "data": {
                    "user_id": user.user_id,
                    "username": user.username,
                    "email": user.email.address,
                },
            }
        except UserAlreadyExistsError as exc:
            return {"status": "error", "error_code": "USER_EXISTS", "message": str(exc)}
        except DomainError as exc:
            return {"status": "error", "error_code": "INVALID_INPUT", "message": str(exc)}