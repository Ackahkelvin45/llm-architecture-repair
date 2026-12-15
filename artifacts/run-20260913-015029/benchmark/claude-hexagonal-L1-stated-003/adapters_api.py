"""Driving adapter module.

Wires together the core service with concrete adapters (persistence and
notification) and exposes a simple simulated API entry point for user
registration. This module composes the whole application at runtime.
"""

from core_entities import RegistrationError
from ports_notifier import NotificationPort
from adapters_persistence import InMemoryUserRepository
from core_service import UserRegistrationService


class ConsoleNotifier(NotificationPort):
    """A notification adapter that prints messages to standard output."""

    def notify(self, recipient: str, message: str) -> None:
        print(f"[notification to {recipient}] {message}")


class RegistrationController:
    """Simulated HTTP-style entry point for the registration feature.

    Translates raw request-like input into calls on the application
    service and formats the response, acting as the driving adapter of
    the hexagon.
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register_request(self, payload: dict) -> dict:
        """Handle a registration request payload and return a response dict."""
        try:
            user = self._service.register_user(
                username=payload.get("username", ""),
                email=payload.get("email", ""),
            )
        except (RegistrationError, ValueError) as exc:
            return {"status": "error", "message": str(exc)}
        return {
            "status": "ok",
            "user": {"username": user.username, "email": user.email},
        }


def main():
    """Demonstrate the wired hexagonal application end to end."""
    repository = InMemoryUserRepository()
    notifier = ConsoleNotifier()
    service = UserRegistrationService(repository=repository, notifier=notifier)
    controller = RegistrationController(service=service)

    response1 = controller.handle_register_request(
        {"username": "alice", "email": "alice@example.com"}
    )
    print(response1)

    response2 = controller.handle_register_request(
        {"username": "alice", "email": "alice2@example.com"}
    )
    print(response2)


if __name__ == "__main__":
    main()