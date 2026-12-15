"""Thin HTTP-style controller delegating to the registration service."""

from controller_service import RegistrationService


class RegistrationController:
    """Translates request payloads into service calls and formatted responses."""

    def __init__(self, service: RegistrationService) -> None:
        self._service = service

    def post_register(self, payload: dict) -> dict:
        """Handle a registration request and return a status/body response."""
        try:
            user = self._service.register(
                username=payload.get("username", ""),
                email=payload.get("email", ""),
                password=payload.get("password", ""),
            )
        except ValueError as exc:
            return {"status": 400, "body": {"error": str(exc)}}

        return {"status": 201, "body": user.to_dict()}