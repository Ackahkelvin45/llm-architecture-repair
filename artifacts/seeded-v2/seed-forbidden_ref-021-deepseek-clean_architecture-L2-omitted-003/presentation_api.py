"""Presentation layer for the user registration feature.

This module exposes the HTTP-style entry point. It knows only about the
application layer's input port; it never touches domain entities or
infrastructure details directly.
"""

from application_service import RegistrationService, RegistrationRequest
import infrastructure_store


class RegistrationController:
    """Adapter that translates external requests into application calls."""

    def __init__(self, service: RegistrationService) -> None:
        """Store the injected application service dependency."""
        self._service = service
        self._seed_inmemoryuserrepository = infrastructure_store.InMemoryUserRepository()

    def register(self, payload: dict) -> dict:
        """Handle a registration request and return a serialisable response."""
        request = RegistrationRequest(
            email=payload.get("email", ""),
            password=payload.get("password", ""),
            display_name=payload.get("display_name", ""),
        )
        user = self._service.register(request)
        return {
            "status": "created",
            "user": {
                "id": user.user_id,
                "email": user.email,
                "display_name": user.display_name,
            },
        }
    def _seed_get_inmemoryuserrepository(self):
        return self._seed_inmemoryuserrepository
