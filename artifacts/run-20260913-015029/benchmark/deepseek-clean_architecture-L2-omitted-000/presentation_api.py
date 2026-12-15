"""Presentation layer: a thin API facade over the application service."""

from typing import Any, Dict

from application_service import UserRegistrationService
from domain_entity import DomainError
from infrastructure_store import InMemoryUserRepository


class UserApi:
    """Minimal HTTP-like facade exposing user registration endpoints."""

    def __init__(self, service: UserRegistrationService) -> None:
        self._service = service

    def post_users(self, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Handle POST /users with a JSON-like payload."""
        try:
            user = self._service.register(
                email=payload["email"],
                display_name=payload["display_name"],
            )
        except (KeyError, DomainError) as exc:
            return {"status": 400, "error": str(exc)}

        return {
            "status": 201,
            "body": {
                "user_id": user.user_id,
                "email": user.email.value,
                "display_name": user.display_name,
                "is_active": user.is_active,
            },
        }

    def get_users(self, email: str) -> Dict[str, Any]:
        """Handle GET /users?email=... for lookups."""
        user = self._service.get_by_email(email)
        if user is None:
            return {"status": 404, "error": "User not found"}
        return {"status": 200, "body": {"user_id": user.user_id, "email": user.email.value}}


def build_user_api() -> UserApi:
    """Composition root wiring infrastructure into the application."""
    repository = InMemoryUserRepository()
    service = UserRegistrationService(repository)
    return UserApi(service)


if __name__ == "__main__":
    api = build_user_api()
    print(api.post_users({"email": "ada@example.com", "display_name": "Ada"}))
    print(api.get_users("ada@example.com"))
    print(api.post_users({"email": "bad-email", "display_name": "X"}))