"""
Presentation layer: HTTP-style API surface for user registration.

Must not import infrastructure. It depends on the application service and
receives concrete adapters via construction (dependency injection).
"""

from application_service import UserRegistrationService


class RegistrationApi:
    """Thin presentation adapter exposing the registration use case."""

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def post_register(self, payload: dict) -> dict:
        try:
            result = self._service.register(
                raw_email=payload.get("email", ""),
                display_name=payload.get("display_name", ""),
            )
            return {
                "status_code": 201,
                "body": {
                    "user_id": result.user_id,
                    "email": result.email,
                    "status": result.status,
                },
            }
        except ValueError as exc:
            return {"status_code": 400, "body": {"error": str(exc)}}

