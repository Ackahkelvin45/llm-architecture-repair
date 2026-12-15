"""Presentation layer exposing the registration use case via a thin API."""

from application_service import RegistrationService
from domain_entity import RegistrationError


class RegistrationController:
    """HTTP-like controller translating requests into service calls.

    properties: external
    """

    def __init__(self, service: RegistrationService) -> None:
        self._service = service

    def handle_register(self, payload: dict) -> dict:
        """Handle a registration request payload.

        Args:
            payload: dict containing 'email' and 'name' keys.

        Returns:
            A response dict with 'status' and either 'user' or 'error'.
        """
        try:
            user = self._service.register(
                email=payload.get("email", ""),
                name=payload.get("name", ""),
            )
        except RegistrationError as exc:
            return {"status": 400, "error": str(exc)}

        return {
            "status": 201,
            "user": {"user_id": user.user_id, "email": user.email, "name": user.name},
        }