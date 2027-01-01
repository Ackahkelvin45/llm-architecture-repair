"""Presentation/composition adapter.

Contains a console-based notification adapter, a thin API-facing
controller class, and a composition-root factory function that wires
core services together with concrete adapters. This module is the only
place where core, ports, and adapters are all brought together.
"""

from core_domain import UserAlreadyExistsError
from core_service import RegistrationService
from ports_notifier import NotificationPort
from adapters_persistence import InMemoryUserRepository


class ConsoleNotifier(NotificationPort):
    """Adapter that "sends" notifications by printing to the console."""

    def send_welcome_message(self, email: str, username: str) -> None:
        print(f"[notification] Welcome {username}! A message was sent to {email}.")


class RegistrationApi:
    """Inbound adapter exposing registration as a simple API surface.

    Translates primitive request data into calls on the application
    service and formats results/errors for a caller (e.g. an HTTP
    handler would delegate here).
    """

    def __init__(self, service: RegistrationService):
        self._service = service

    def handle_register_request(self, payload: dict) -> dict:
        """Handle a registration request dict and return a response dict."""
        username = payload.get("username", "")
        email = payload.get("email", "")
        try:
            user = self._service.register_user(username=username, email=email)
        except UserAlreadyExistsError as exc:
            return {"status": "error", "message": str(exc)}
        except ValueError as exc:
            return {"status": "error", "message": str(exc)}

        return {
            "status": "ok",
            "user": {
                "id": user.user_id,
                "username": user.username,
                "email": user.email,
            },
        }


def create_app() -> RegistrationApi:
    """Composition root: wires concrete adapters into the core service."""
    repository = InMemoryUserRepository()
    notifier = ConsoleNotifier()
    service = RegistrationService(repository=repository, notifier=notifier)
    return RegistrationApi(service=service)


if __name__ == "__main__":
    api = create_app()

    response1 = api.handle_register_request({"username": "alice", "email": "alice@example.com"})
    print(response1)

    response2 = api.handle_register_request({"username": "alice", "email": "alice2@example.com"})
    print(response2)

    response3 = api.handle_register_request({"username": "bob", "email": "bob@example.com"})
    print(response3)