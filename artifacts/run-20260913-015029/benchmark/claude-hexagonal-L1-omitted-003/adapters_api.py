"""API (driving) adapter module.

Simulates a primary/driving adapter such as an HTTP API layer that
receives external requests and translates them into calls on the
inbound port of the application core.
"""

from core_domain import (
    UserRegistrationService,
    UserAlreadyExistsError,
    InvalidRegistrationDataError,
)
from ports_input import RegistrationInputPort
from adapters_persistence import InMemoryUserRepository
from adapters_notification import ConsoleNotificationAdapter


class RegistrationApiAdapter:
    """Driving adapter exposing a simple request/response API for registration."""

    def __init__(self, registration_service: RegistrationInputPort):
        self._registration_service = registration_service

    def handle_registration_request(self, payload: dict) -> dict:
        """Translate an incoming request payload into a use case call."""
        username = payload.get("username", "")
        email = payload.get("email", "")

        try:
            user = self._registration_service.register_user(username, email)
            return {"status": 201, "body": {"username": user.username, "email": user.email}}
        except UserAlreadyExistsError as exc:
            return {"status": 409, "body": {"error": str(exc)}}
        except InvalidRegistrationDataError as exc:
            return {"status": 400, "body": {"error": str(exc)}}


def build_application() -> RegistrationApiAdapter:
    """Wire adapters and core service together (composition root)."""
    repository = InMemoryUserRepository()
    notifier = ConsoleNotificationAdapter()
    service = UserRegistrationService(user_repository=repository, notifier=notifier)
    return RegistrationApiAdapter(registration_service=service)


if __name__ == "__main__":
    api = build_application()

    response1 = api.handle_registration_request({"username": "alice", "email": "alice@example.com"})
    print(response1)

    response2 = api.handle_registration_request({"username": "alice", "email": "alice2@example.com"})
    print(response2)

    response3 = api.handle_registration_request({"username": "bob", "email": "not-an-email"})
    print(response3)