"""Presentation layer: a thin HTTP-like controller for registration.

Translates plain dict requests/responses into application layer calls.
Must not import infrastructure modules directly; it only depends on the
application service abstraction passed in via constructor injection.
"""

from application_service import (
    UserRegistrationService,
    RegisterUserRequest,
    ApplicationError,
)


class RegistrationController:
    """Handles incoming registration requests and formats responses.

    Acts as an adapter between an external transport (e.g. HTTP) and the
    application service, without containing business logic itself.
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def register_user(self, payload: dict) -> dict:
        """Process a registration payload and return a response dict."""
        try:
            request = RegisterUserRequest(
                username=payload.get("username", ""),
                email=payload.get("email", ""),
                password=payload.get("password", ""),
            )
            result = self._service.register(request)
            return {
                "status": "success",
                "user": {
                    "id": result.user_id,
                    "username": result.username,
                    "email": result.email,
                },
            }
        except ApplicationError as exc:
            return {"status": "error", "message": str(exc)}