"""Presentation layer: simulated HTTP/API controller.

Translates external-facing request/response dictionaries into calls on
the application service, and maps domain/application errors to
appropriate response shapes. No business logic lives here.
"""

from domain_entity import DomainError
from application_service import UserRegistrationService


class UserRegistrationController:
    """Handles incoming 'requests' for the user registration endpoint."""

    def __init__(self, registration_service: UserRegistrationService):
        self._service = registration_service

    def handle_register(self, request: dict) -> dict:
        """Process a registration request dict and return a response dict.

        Expected request keys: 'username', 'email', 'password'.
        """
        try:
            username = request.get("username", "")
            email = request.get("email", "")
            password = request.get("password", "")

            user = self._service.register_user(username, email, password)

            return {
                "status": 201,
                "body": {
                    "user_id": user.user_id,
                    "username": user.username,
                    "email": user.email.value,
                },
            }
        except DomainError as exc:
            return {"status": 400, "body": {"error": str(exc)}}
        except Exception as exc:  # pragma: no cover - defensive fallback
            return {"status": 500, "body": {"error": f"Internal error: {exc}"}}