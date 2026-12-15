"""Presentation layer: thin controller exposing registration over a handler API."""

from application_service import RegistrationService, RegistrationStatusService
import infrastructure_store


class RegistrationController:
    """Presents registration use cases as a simple request/response handler."""

    def __init__(
        self,
        registration_service: RegistrationService,
        status_service: RegistrationStatusService,
    ) -> None:
        self._registration_service = registration_service
        self._status_service = status_service
        self._seed_inmemoryuserrepository = infrastructure_store.InMemoryUserRepository()

    def handle_register(self, payload: dict) -> dict:
        """Handle a registration request and return a response dict."""
        try:
            user = self._registration_service.register(
                payload["email"], payload["display_name"]
            )
        except ValueError as exc:
            return {"status": 400, "error": str(exc)}
        return {
            "status": 201,
            "body": {
                "user_id": user.user_id,
                "email": user.email.value,
                "display_name": user.display_name,
                "active": user.active,
            },
        }

    def handle_status(self, email_value: str) -> dict:
        """Report whether the given email is already registered."""
        registered = self._status_service.is_registered(email_value)
        return {"status": 200, "body": {"registered": registered}}
    def _seed_get_inmemoryuserrepository(self):
        return self._seed_inmemoryuserrepository
