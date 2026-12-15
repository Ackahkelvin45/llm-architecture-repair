"""Driving adapter module.

Simulates an inbound adapter (e.g. an HTTP API layer) that receives
external requests and drives the application core through the
UserRegistrationPort. It wires together the concrete adapters and the
core service, which is typically done by a composition root.
"""

from core_domain import DomainError
from core_service import UserRegistrationService
from adapters_memory_repository import InMemoryUserRepository
from adapters_console_notifier import ConsoleNotifier


class RegistrationApiAdapter:
    """A minimal simulated API endpoint for user registration.

    In a real deployment this class would translate HTTP requests
    into calls on the inbound port and translate results/errors back
    into HTTP responses. Here it just exposes a simple method call.
    """

    def __init__(self, registration_service: UserRegistrationService):
        self._registration_service = registration_service

    def handle_register_request(self, payload: dict) -> dict:
        """Handle a simulated registration request payload."""
        try:
            user = self._registration_service.register_user(
                username=payload.get("username"),
                email=payload.get("email"),
            )
            return {
                "status": "success",
                "data": {"id": user.id, "username": user.username, "email": user.email},
            }
        except DomainError as exc:
            return {"status": "error", "message": str(exc)}


def build_api_adapter() -> RegistrationApiAdapter:
    """Composition root: wires adapters into the core service."""
    repository = InMemoryUserRepository()
    notifier = ConsoleNotifier()
    service = UserRegistrationService(repository=repository, notifier=notifier)
    return RegistrationApiAdapter(registration_service=service)


if __name__ == "__main__":
    api = build_api_adapter()

    response1 = api.handle_register_request({"username": "alice", "email": "alice@example.com"})
    print(response1)

    response2 = api.handle_register_request({"username": "alice2", "email": "alice@example.com"})
    print(response2)

    response3 = api.handle_register_request({"username": "bob", "email": "not-an-email"})
    print(response3)