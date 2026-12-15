"""Presentation layer: thin transport adapter over the application service.

Wires the concrete infrastructure store into the application service and
exposes request-shaped functions that return plain data.
"""

from application_service import RegistrationService
from infrastructure_store import InMemoryUserStore


class UserApi:
    """HTTP-like facade exposing user registration as request/response dicts."""

    def __init__(self, store: InMemoryUserStore | None = None) -> None:
        self._store = store or InMemoryUserStore()
        self._service = RegistrationService(self._store)

    def register_user(self, payload: dict) -> tuple[int, dict]:
        """Handle a registration request; return (status_code, body)."""
        email = payload.get("email")
        display_name = payload.get("display_name")

        if email is None or display_name is None:
            return 400, {"error": "email and display_name are required"}

        result = self._service.register(email, display_name)

        if not result.ok:
            status = 409 if "already registered" in (result.error or "") else 400
            return status, {"error": result.error}

        user = result.user
        return 201, {
            "id": user.user_id,
            "email": user.email,
            "display_name": user.display_name,
        }


if __name__ == "__main__":
    api = UserApi()
    print(api.register_user({"email": "ada@example.com", "display_name": "Ada"}))
    print(api.register_user({"email": "ada@example.com", "display_name": "Ada"}))
    print(api.register_user({"email": "not-an-email", "display_name": "Bob"}))
    print(api.register_user({"email": "bob@example.com", "display_name": "Bob"}))