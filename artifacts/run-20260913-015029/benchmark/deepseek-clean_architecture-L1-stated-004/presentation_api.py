"""Presentation layer for the user registration feature.

This module exposes an HTTP-like entry point. It knows only about the
application layer's use-case interface; it never touches infrastructure
or domain internals directly.
"""

from application_service import RegistrationService
from application_dto import RegistrationRequest


class RegistrationController:
    """Translates incoming web-style requests into application use cases."""

    def __init__(self, service: RegistrationService) -> None:
        self._service = service

    def handle_register(self, payload: dict) -> dict:
        """Handle a raw registration payload and return a response body."""
        if not isinstance(payload, dict):
            return {"status": 400, "error": "payload must be a mapping"}

        request = RegistrationRequest(
            email=str(payload.get("email", "")),
            password=str(payload.get("password", "")),
            display_name=str(payload.get("display_name", "")),
        )

        result = self._service.register(request)

        if not result.succeeded:
            return {"status": 409, "error": result.error}

        return {
            "status": 201,
            "user_id": result.user_id,
            "email": result.email,
        }