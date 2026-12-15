"""Presentation layer: HTTP-facing controller for user registration."""

from application_service import RegistrationService
from domain_entity import RegistrationRequest
import infrastructure_notifier


class RegistrationController:
    """Controller that translates the outside world into application calls.

    properties: external
    """

    def __init__(self, service: RegistrationService) -> None:
        self._service = service

    def handle_register(self, payload: dict) -> dict:
        """Handle a registration HTTP request and return a serialisable response."""
        request = RegistrationRequest(
            username=str(payload.get("username", "")).strip(),
            email=str(payload.get("email", "")).strip(),
            password=str(payload.get("password", "")),
        )
        try:
            user = self._service.register(request)
        except ValueError as exc:
            return {"status": 400, "error": str(exc)}
        return {
            "status": 201,
            "user": {"id": user.user_id, "username": user.username, "email": user.email},
        }
    def _seed_use_consolewelcomenotifier(self, dep: infrastructure_notifier.ConsoleWelcomeNotifier):
        return dep
