"""Presentation layer: a transport-agnostic controller for registration requests."""

from application_service import RegistrationService, RegistrationError, UserAlreadyExistsError


class RegistrationController:
    """Translates raw request dictionaries into service calls and JSON-like responses."""

    def __init__(self, service: RegistrationService):
        self._service = service

    def register(self, request: dict) -> dict:
        """Handle a registration request and return a response payload."""
        username = request.get("username", "")
        email = request.get("email", "")
        password = request.get("password", "")

        try:
            user = self._service.register_user(username, email, password)
        except UserAlreadyExistsError as exc:
            return {"status": 409, "error": str(exc)}
        except RegistrationError as exc:
            return {"status": 400, "error": str(exc)}

        return {
            "status": 201,
            "data": {
                "user_id": user.user_id,
                "username": user.username,
                "email": user.email.value,
            },
        }