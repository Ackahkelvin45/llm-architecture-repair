"""Adapters layer: driving adapter exposing the core via a simple API.

Simulates an HTTP/CLI entrypoint that translates external requests into
calls against the application core (UserRegistrationService).
"""

from core_service import UserRegistrationService, RegistrationError
from adapters_repository import InMemoryUserRepository
from adapters_notification import ConsoleNotificationAdapter


class RegistrationApiController:
    """Driving adapter simulating a REST endpoint for user registration."""

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_post_register(self, payload: dict) -> dict:
        """Simulate handling a POST /register request."""
        try:
            user = self._service.register_user(
                username=payload.get("username", ""),
                email=payload.get("email", ""),
            )
            return {"status": 201, "body": {"username": user.username, "email": user.email}}
        except RegistrationError as exc:
            return {"status": 400, "body": {"error": str(exc)}}

    def handle_get_user(self, username: str) -> dict:
        """Simulate handling a GET /users/{username} request."""
        try:
            user = self._service.get_user(username)
            return {"status": 200, "body": {"username": user.username, "email": user.email}}
        except RegistrationError as exc:
            return {"status": 404, "body": {"error": str(exc)}}


def build_default_controller() -> RegistrationApiController:
    """Wire up adapters and core service into a ready-to-use controller."""
    repository = InMemoryUserRepository()
    notifier = ConsoleNotificationAdapter()
    service = UserRegistrationService(repository, notifier)
    return RegistrationApiController(service)


if __name__ == "__main__":
    controller = build_default_controller()

    print(controller.handle_post_register({"username": "alice", "email": "alice@example.com"}))
    print(controller.handle_post_register({"username": "alice", "email": "alice2@example.com"}))
    print(controller.handle_get_user("alice"))
    print(controller.handle_get_user("bob"))