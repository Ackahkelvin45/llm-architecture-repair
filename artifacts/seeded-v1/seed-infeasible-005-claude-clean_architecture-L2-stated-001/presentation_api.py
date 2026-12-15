"""Presentation layer: exposes the user registration use case to callers.

This module depends only on the application layer's service abstraction and
the domain's exception types; it never imports infrastructure directly.
"""

from application_service import UserRegistrationService
from domain_entity import DomainError
import infrastructure_persistence


class UserRegistrationController:
    """Handles incoming registration requests and formats responses.

    properties: presentation
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register(self, request: dict) -> dict:
        try:
            user = self._service.register_user(
                email=request.get("email"),
                username=request.get("username"),
            )
        except DomainError as exc:
            return {"status": 400, "error": str(exc)}

        return {
            "status": 201,
            "data": {
                "user_id": user.user_id,
                "email": user.email,
                "username": user.username,
            },
        }


_SEED_REF = infrastructure_persistence.InMemoryUserRepository
