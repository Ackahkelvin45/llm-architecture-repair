"""Presentation layer: a minimal HTTP-like controller for registration.

Translates raw dict-based "requests" into application DTOs, invokes the
use case, and translates results/errors back into response dicts. This
stands in for a real web framework's request handler.
"""

from domain_entity import DomainError, DuplicateUserError
from application_service import UserRegistrationService, RegistrationRequest


class RegistrationController:
    """Presentation-layer controller exposing the registration use case."""

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register(self, payload: dict) -> dict:
        """Handle an incoming registration payload and return a response dict.

        Mimics how a web framework view function would dispatch to the
        application layer and shape an HTTP-style JSON response.
        """
        try:
            request = RegistrationRequest(
                username=payload.get("username", ""),
                email=payload.get("email", ""),
                password=payload.get("password", ""),
            )
            result = self._service.register(request)
            return {
                "status": 201,
                "body": {
                    "user_id": result.user_id,
                    "username": result.username,
                    "email": result.email,
                },
            }
        except DuplicateUserError as exc:
            return {"status": 409, "body": {"error": str(exc)}}
        except DomainError as exc:
            return {"status": 400, "body": {"error": str(exc)}}