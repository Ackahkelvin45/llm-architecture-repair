"""Presentation layer: a simple request/response controller.

Depends only on the application layer, simulating an HTTP API surface
without any real web framework (to keep dependencies plain Python).
"""

from application_service import RegistrationService, RegisterUserRequest
from domain_entity import DuplicateUserError, InvalidEmailError, InvalidUsernameError


class RegistrationController:
    """Adapts raw request payloads to the registration application service."""

    def __init__(self, service: RegistrationService):
        self._service = service

    def handle_register_request(self, payload: dict) -> dict:
        """Process a registration request payload and return a response dict.

        Mimics an HTTP handler by returning a status code and body,
        translating domain/application errors into client-facing messages.
        """
        try:
            request = RegisterUserRequest(
                username=payload.get("username", ""),
                email=payload.get("email", ""),
                password=payload.get("password", ""),
            )
            response = self._service.register_user(request)
            return {
                "status": 201,
                "body": {
                    "user_id": response.user_id,
                    "username": response.username,
                    "email": response.email,
                },
            }
        except (InvalidUsernameError, InvalidEmailError, ValueError) as exc:
            return {"status": 400, "body": {"error": str(exc)}}
        except DuplicateUserError as exc:
            return {"status": 409, "body": {"error": str(exc)}}