"""Presentation layer: translates external requests into application calls.

This simulates a thin HTTP/API controller layer. It knows how to parse
raw input dictionaries (as if they came from JSON request bodies) and
shape responses, but delegates all business logic to the application
layer's RegistrationService.
"""

from application_service import RegistrationService, RegistrationRequest


class RegistrationAPI:
    """Presentation-layer controller exposing the registration use case.

    Acts as the boundary between the outside world (HTTP, CLI, etc.) and
    the application layer. Contains no business rules itself.
    """

    def __init__(self, registration_service: RegistrationService):
        self._registration_service = registration_service

    def handle_register(self, payload: dict) -> dict:
        """Handle an incoming registration request payload.

        Expects keys: 'username', 'email', 'password'. Returns a plain
        dict suitable for serialising as a JSON HTTP response.
        """
        missing = [k for k in ("username", "email", "password") if k not in payload]
        if missing:
            return {
                "status_code": 400,
                "body": {"error": f"Missing fields: {', '.join(missing)}"},
            }

        request = RegistrationRequest(
            username=payload["username"],
            email=payload["email"],
            password=payload["password"],
        )
        result = self._registration_service.register(request)

        if result.success:
            return {"status_code": 201, "body": {"user": result.user_data}}
        return {"status_code": 409, "body": {"error": result.error}}