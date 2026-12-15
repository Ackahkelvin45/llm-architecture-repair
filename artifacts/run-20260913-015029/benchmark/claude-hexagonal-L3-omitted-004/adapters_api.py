"""Adapters layer: driving (primary) adapter exposing the core via a simple API."""

from core_service import RegistrationService, RegistrationError
from adapters_persistence import InMemoryUserRepository
from adapters_notification import ConsoleNotificationAdapter


class RegistrationController:
    """A driving adapter that translates external requests into core calls.

    This simulates an inbound HTTP/CLI layer. It depends only on the
    `RegistrationService` (the application core) and knows nothing about
    how users are stored or notified.
    """

    def __init__(self, service: RegistrationService):
        self._service = service

    def handle_register_request(self, payload: dict) -> dict:
        """Handle an incoming registration request (e.g., from an HTTP body)."""
        try:
            user = self._service.register_user(
                username=payload.get("username", ""),
                email=payload.get("email", ""),
            )
        except RegistrationError as exc:
            return {"status": "error", "message": str(exc)}
        return {
            "status": "ok",
            "user_id": user.user_id,
            "username": user.username,
            "email": user.email.value,
        }

    def handle_deactivate_request(self, username: str) -> dict:
        """Handle an incoming deactivation request."""
        try:
            user = self._service.deactivate_user(username)
        except RegistrationError as exc:
            return {"status": "error", "message": str(exc)}
        return {"status": "ok", "username": user.username, "active": user.active}


def build_application() -> RegistrationController:
    """Wire together adapters and the core service (composition root)."""
    repository = InMemoryUserRepository()
    notifier = ConsoleNotificationAdapter()
    service = RegistrationService(repository=repository, notifier=notifier)
    return RegistrationController(service)


if __name__ == "__main__":
    controller = build_application()

    result1 = controller.handle_register_request(
        {"username": "alice", "email": "alice@example.com"}
    )
    print(result1)

    result2 = controller.handle_register_request(
        {"username": "alice", "email": "alice2@example.com"}
    )
    print(result2)

    result3 = controller.handle_deactivate_request("alice")
    print(result3)