"""Presentation layer: translates external requests into application calls.

This module depends on the application layer only, never on concrete
infrastructure, so alternative delivery mechanisms (HTTP, CLI, RPC) can
be swapped without touching business rules or persistence details.
"""

from typing import Dict, Any

from application_service import UserRegistrationService, UserAlreadyExistsError


class RegistrationController:
    """Handles incoming registration requests and formats responses.

    Acts as a thin adapter between the outside world (e.g. an HTTP
    framework) and the UserRegistrationService use case.
    """

    def __init__(self, registration_service: UserRegistrationService):
        self._registration_service = registration_service

    def handle_registration_request(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Process a raw registration request payload and return a response dict."""
        email = payload.get("email", "")
        username = payload.get("username", "")

        try:
            user = self._registration_service.register_user(email=email, username=username)
        except UserAlreadyExistsError as exc:
            return {"status": "error", "message": str(exc)}
        except ValueError as exc:
            return {"status": "error", "message": str(exc)}

        return {
            "status": "success",
            "user": {
                "id": user.user_id,
                "email": user.email,
                "username": user.username,
            },
        }