"""Presentation layer for user registration.

Exposes a thin, framework-free API surface that translates HTTP-like
requests into application commands and responses back into status/payloads.
"""

from __future__ import annotations

from typing import Any, Dict, Tuple

from application_service import RegistrationService


class RegistrationApi:
    """Presentation controller exposing the user registration endpoint."""

    def __init__(self, registration_service: RegistrationService) -> None:
        self._registration_service = registration_service

    def post_register(self, payload: Dict[str, Any]) -> Tuple[int, Dict[str, Any]]:
        """Handle a registration request and return (status_code, body)."""
        email = payload.get("email")
        password = payload.get("password")
        display_name = payload.get("display_name")

        if not isinstance(email, str) or not isinstance(password, str) or not isinstance(display_name, str):
            return 400, {"error": "email, password and display_name are required strings"}

        try:
            result = self._registration_service.register(email, password, display_name)
        except ValueError as exc:
            return 400, {"error": str(exc)}

        return 201, {"user_id": result["user_id"], "email": result["email"]}

    def get_user(self, user_id: str) -> Tuple[int, Dict[str, Any]]:
        """Handle a user lookup request and return (status_code, body)."""
        try:
            user = self._registration_service.get_user(user_id)
        except LookupError as exc:
            return 404, {"error": str(exc)}

        return 200, {
            "user_id": user.user_id,
            "email": user.email,
            "display_name": user.display_name,
        }