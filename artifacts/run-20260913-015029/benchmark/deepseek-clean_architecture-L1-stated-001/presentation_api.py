"""Presentation layer for the user registration feature."""

from application_service import RegistrationService


class RegistrationAPI:
    """Thin entry point that maps requests to the registration service."""

    def __init__(self, service: RegistrationService) -> None:
        self._service = service

    def register(self, username: str, email: str, password: str) -> dict:
        """Handle a registration request and return a response payload."""
        try:
            user = self._service.register(username, email, password)
        except ValueError as exc:
            return {"status": "error", "message": str(exc)}
        return {
            "status": "ok",
            "user": {"id": user.id, "username": user.username, "email": user.email},
        }