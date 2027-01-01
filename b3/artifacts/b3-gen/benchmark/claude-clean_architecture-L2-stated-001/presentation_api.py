"""Presentation layer: request handling for user registration."""

from application_service import RegisterUserService
from domain_entity import UsernameTakenError, InvalidRegistrationError


class RegistrationController:
    """Handles incoming registration requests and formats responses.

    Translates plain request dictionaries (as might arrive from an HTTP
    framework) into calls against the application service, and converts
    domain errors into presentation-friendly response payloads.
    """

    def __init__(self, register_user_service: RegisterUserService):
        self._service = register_user_service

    def handle_register(self, request: dict) -> dict:
        """Process a registration request dict and return a response dict."""
        username = request.get("username", "")
        email = request.get("email", "")

        try:
            user = self._service.register_user(username=username, email=email)
        except UsernameTakenError as exc:
            return {"status": 409, "error": str(exc)}
        except InvalidRegistrationError as exc:
            return {"status": 400, "error": str(exc)}

        return {
            "status": 201,
            "data": {
                "id": user.user_id,
                "username": user.username,
                "email": user.email,
            },
        }