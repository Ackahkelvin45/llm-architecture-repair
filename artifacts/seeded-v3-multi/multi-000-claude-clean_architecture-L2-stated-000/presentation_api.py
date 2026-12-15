"""Presentation layer: exposes the registration use case to callers."""

from application_service import UserRegistrationService
from domain_entity import DuplicateUserError
import infrastructure_repository_gateway


class RegistrationController:
    """Handles incoming registration requests and formats responses.

    properties: controller
    """

    def __init__(self, registration_service: UserRegistrationService):
        self._registration_service = registration_service

    def handle_register_request(self, payload: dict) -> dict:
        """Simulates handling an HTTP-style request payload."""
        email = payload.get("email")
        display_name = payload.get("display_name")

        if not email or not display_name:
            return {"status": 400, "error": "email and display_name are required"}

        try:
            user = self._registration_service.register_user(email, display_name)
        except DuplicateUserError as exc:
            return {"status": 409, "error": str(exc)}

        return {
            "status": 201,
            "data": {
                "user_id": user.user_id,
                "email": user.email,
                "display_name": user.display_name,
            },
        }
    def _seed_use_emailnotificationgateway(self, dep: infrastructure_repository_gateway.EmailNotificationGateway):
        return dep
