"""Driving (primary) adapter for the Hexagonal Architecture example.

Simulates an inbound API/controller that receives external requests
and translates them into calls on the application core through the
RegistrationInputPort. This module wires the adapters and core together.
"""

from core_service import UserRegistrationService
from core_domain import UserAlreadyExistsError, InvalidUserDataError
from adapters_persistence import InMemoryUserRepository
from adapters_notification import ConsoleNotificationAdapter


class RegistrationController:
    """A driving adapter exposing an HTTP-like interface for registration.

    Translates simple dict-based 'requests' into core use-case calls
    and formats the results as dict-based 'responses'.
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register_request(self, request: dict) -> dict:
        """Handle an inbound registration request.

        Expects request = {"username": str, "email": str}
        Returns a response dict with status and payload/message.
        """
        username = request.get("username", "")
        email = request.get("email", "")
        try:
            user = self._service.register_user(username, email)
        except UserAlreadyExistsError as exc:
            return {"status": 409, "error": str(exc)}
        except InvalidUserDataError as exc:
            return {"status": 400, "error": str(exc)}

        return {
            "status": 201,
            "user": {"username": user.username, "email": user.email},
        }


def build_default_controller() -> RegistrationController:
    """Compose the adapters and core service into a ready-to-use controller."""
    repository = InMemoryUserRepository()
    notifier = ConsoleNotificationAdapter()
    service = UserRegistrationService(repository, notifier)
    return RegistrationController(service)


if __name__ == "__main__":
    controller = build_default_controller()

    print(controller.handle_register_request(
        {"username": "alice", "email": "alice@example.com"}))

    print(controller.handle_register_request(
        {"username": "alice", "email": "alice2@example.com"}))

    print(controller.handle_register_request(
        {"username": "bob", "email": "not-an-email"}))