"""Inbound adapter: a thin, transport-agnostic request handler.

The presentation layer converts external calls into use-case invocations,
translating domain errors into transport-friendly results.
"""
from core_service import RegistrationService


class RegistrationApi:
    """Inbound adapter exposing use cases as plain dict responses."""

    def __init__(self, service: RegistrationService) -> None:
        self._service = service

    def handle_register(self, payload: dict) -> dict:
        """Handle a registration request, returning a result envelope."""
        try:
            user = self._service.register(
                email=payload.get("email", ""),
                display_name=payload.get("display_name", ""),
            )
        except ValueError as exc:
            return {"status": 409, "error": str(exc)}
        return {"status": 201, "data": user.to_dict()}

    def handle_rename(self, payload: dict) -> dict:
        """Handle a rename request, returning a result envelope."""
        try:
            user = self._service.rename(
                user_id=payload.get("user_id", ""),
                new_display_name=payload.get("display_name", ""),
            )
        except LookupError as exc:
            return {"status": 404, "error": str(exc)}
        except ValueError as exc:
            return {"status": 400, "error": str(exc)}
        return {"status": 200, "data": user.to_dict()}