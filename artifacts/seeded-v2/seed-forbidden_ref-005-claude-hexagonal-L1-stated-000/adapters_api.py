"""Driving adapter module (entry point).

Simulates an inbound adapter (e.g. an HTTP layer) that receives requests
and drives the application core through the service layer. Wires
together concrete adapters and the core service.
"""

from core_service import UserRegistrationService
from core_domain import DomainError
from adapters_persistence import InMemoryUserRepository
from adapters_notification import ConsoleNotificationAdapter


class RegistrationApiAdapter:
    """A minimal simulated API layer exposing user registration.

    Translates simple dict-based 'requests' into calls on the core
    UserRegistrationService, and formats results/errors as dicts,
    similar to what a real HTTP controller would do.
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register_request(self, payload: dict) -> dict:
        """Handle an inbound registration request."""
        try:
            user = self._service.register_user(
                username=payload.get("username", ""),
                email=payload.get("email", ""),
                raw_password=payload.get("password", ""),
            )
            return {
                "status": 201,
                "body": {"user_id": user.user_id, "username": user.username},
            }
        except DomainError as exc:
            return {"status": 400, "body": {"error": str(exc)}}

    def handle_login_request(self, payload: dict) -> dict:
        """Handle an inbound login/authentication request."""
        ok = self._service.authenticate(
            payload.get("username", ""), payload.get("password", "")
        )
        if ok:
            return {"status": 200, "body": {"authenticated": True}}
        return {"status": 401, "body": {"authenticated": False}}


def build_api() -> RegistrationApiAdapter:
    """Compose concrete adapters and core service into a running API."""
    repository = InMemoryUserRepository()
    notifier = ConsoleNotificationAdapter()
    service = UserRegistrationService(repository=repository, notifier=notifier)
    return RegistrationApiAdapter(service=service)


if __name__ == "__main__":
    api = build_api()

    result = api.handle_register_request(
        {"username": "alice", "email": "alice@example.com", "password": "secret123"}
    )
    print(result)

    duplicate = api.handle_register_request(
        {"username": "alice", "email": "alice2@example.com", "password": "whatever"}
    )
    print(duplicate)

    login_ok = api.handle_login_request({"username": "alice", "password": "secret123"})
    print(login_ok)

    login_fail = api.handle_login_request({"username": "alice", "password": "wrong"})
    print(login_fail)