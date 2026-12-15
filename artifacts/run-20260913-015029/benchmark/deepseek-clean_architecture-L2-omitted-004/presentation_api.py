"""Presentation layer: a tiny HTTP-like facade over the application service."""

from __future__ import annotations

from typing import Any, Dict

from application_service import RegistrationService
from domain_entity import DomainError
from infrastructure_store import InMemoryUserStore


class RegistrationApi:
    """Adapter that translates requests into application service calls.

    Returns plain dict payloads in a shape suitable for JSON serialisation.
    """

    def __init__(self, service: RegistrationService) -> None:
        self._service = service

    def post_register(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle a registration request and map the result to a response."""
        try:
            user = self._service.register(
                email=payload.get("email", ""),
                name=payload.get("name", ""),
                password=payload.get("password", ""),
            )
        except DomainError as exc:
            return {"status": 400, "error": str(exc)}
        return {
            "status": 201,
            "body": {
                "user_id": user.user_id,
                "email": user.email,
                "name": user.name,
                "is_active": user.is_active,
            },
        }

    def post_deactivate(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle a deactivation request."""
        try:
            user = self._service.deactivate(payload.get("email", ""))
        except DomainError as exc:
            return {"status": 404, "error": str(exc)}
        return {"status": 200, "body": {"user_id": user.user_id, "is_active": False}}

    def get_users(self) -> Dict[str, Any]:
        """Handle a listing request."""
        users = self._service.list_users()
        return {
            "status": 200,
            "body": [
                {"user_id": u.user_id, "email": u.email, "name": u.name,
                 "is_active": u.is_active}
                for u in users
            ],
        }


def build_app() -> RegistrationApi:
    """Composition root: wire infrastructure into the application service."""
    store = InMemoryUserStore()
    service = RegistrationService(repository=store)
    return RegistrationApi(service=service)