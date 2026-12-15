"""Presentation layer exposing the registration use case to clients."""

from application_service import RegistrationService, RegistrationError


class RegistrationController:
    """Handles incoming registration requests and delegates to the service."""

    def __init__(self, service: RegistrationService):
        self._service = service

    def handle_register_request(self, payload: dict) -> dict:
        try:
            user = self._service.register(
                user_id=payload.get("user_id"),
                email=payload.get("email"),
                name=payload.get("name"),
            )
        except RegistrationError as exc:
            return {"status": "error", "message": str(exc)}

        return {
            "status": "ok",
            "user": {
                "id": user.user_id,
                "email": user.email,
                "name": user.name,
            },
        }