"""Adapters layer: driving (inbound) adapter simulating an HTTP API.

This module represents the entry point that a real web framework
(e.g. Flask/FastAPI) would use to expose the RegistrationInboundPort
to external clients. Here it is simulated with plain Python functions
and a simple request/response dictionary structure.
"""

from core_domain import DomainError
from core_service import UserRegistrationService
from ports_repository import RegistrationInboundPort
from adapters_repository import InMemoryUserRepository
from adapters_notification import ConsoleNotificationAdapter


class RegistrationApiAdapter:
    """Simulated REST API controller for user registration.

    Translates simple dict-based "HTTP requests" into calls against the
    inbound port (RegistrationInboundPort), and formats results back
    into dict-based "HTTP responses".
    """

    def __init__(self, registration_service: RegistrationInboundPort):
        self._service = registration_service

    def handle_register_request(self, request: dict) -> dict:
        """Handle a registration request payload.

        Expected request shape: {"username": str, "email": str}
        Returns a response dict with a status code and body.
        """
        username = request.get("username")
        email = request.get("email")

        try:
            user = self._service.register_user(username, email)
            return {
                "status": 201,
                "body": {
                    "user_id": user.user_id,
                    "username": user.username,
                    "email": user.email,
                    "active": user.active,
                },
            }
        except (DomainError, ValueError) as exc:
            return {"status": 400, "body": {"error": str(exc)}}


def build_application() -> RegistrationApiAdapter:
    """Wire together adapters and core service (composition root)."""
    repository = InMemoryUserRepository()
    notifier = ConsoleNotificationAdapter()
    service = UserRegistrationService(repository, notifier)
    return RegistrationApiAdapter(service)


if __name__ == "__main__":
    api = build_application()

    response1 = api.handle_register_request(
        {"username": "alice", "email": "alice@example.com"}
    )
    print("Response 1:", response1)

    response2 = api.handle_register_request(
        {"username": "bob", "email": "alice@example.com"}
    )
    print("Response 2:", response2)