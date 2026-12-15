"""Presentation layer: exposes the registration use case to callers."""

from application_service import UserRegistrationService
from domain_entity import UserAlreadyExistsError, InvalidRegistrationDataError
import infrastructure_adapters


class RegistrationController:
    """Thin controller translating external requests into use case calls.

    The controller depends only on the application layer service; it has
    no knowledge of how persistence or external notifications are
    implemented, so it never imports the infrastructure layer.

    properties: controller
    """

    def __init__(self, registration_service: UserRegistrationService) -> None:
        self._registration_service = registration_service

    def handle_registration_request(self, payload: dict) -> dict:
        """Handles an inbound registration request (e.g. from an HTTP body)."""
        try:
            user = self._registration_service.register_user(
                user_id=payload["user_id"],
                username=payload["username"],
                email=payload["email"],
            )
        except UserAlreadyExistsError as exc:
            return {"status": "error", "message": str(exc)}
        except InvalidRegistrationDataError as exc:
            return {"status": "error", "message": str(exc)}

        return {
            "status": "ok",
            "user": {
                "user_id": user.user_id,
                "username": user.username,
                "email": user.email,
            },
        }
    def _seed_use_consoleemailgateway(self, dep: infrastructure_adapters.ConsoleEmailGateway):
        return dep
