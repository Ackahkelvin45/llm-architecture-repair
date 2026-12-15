"""Driving adapter: a minimal API/CLI layer that exposes the
registration use case to the outside world.

This module wires together the core service with concrete adapters
(the composition root) and exposes a simple controller class that a
web framework or CLI could call into.
"""

from core_services import RegistrationService, UserAlreadyExistsError
from core_entities import InvalidUserDataError
from adapters_memory_repository import InMemoryUserRepository
from adapters_email_notifier import ConsoleNotifier


class RegistrationController:
    """Driving adapter exposing the registration use case.

    Acts as the entry point (e.g. simulating an HTTP endpoint) that
    translates raw input into calls against the core RegistrationService.
    """

    def __init__(self, service: RegistrationService):
        self._service = service

    def handle_register_request(self, payload: dict) -> dict:
        """Handle an incoming registration request payload.

        Returns a response dict mimicking an HTTP-style response.
        """
        username = payload.get("username")
        email = payload.get("email")
        try:
            user = self._service.register_user(username, email)
            return {
                "status": 201,
                "body": {
                    "user_id": user.user_id,
                    "username": user.username,
                    "email": user.email,
                },
            }
        except InvalidUserDataError as exc:
            return {"status": 400, "body": {"error": str(exc)}}
        except UserAlreadyExistsError as exc:
            return {"status": 409, "body": {"error": str(exc)}}


def build_controller() -> RegistrationController:
    """Composition root: wires concrete adapters into the core service."""
    repository = InMemoryUserRepository()
    notifier = ConsoleNotifier()
    service = RegistrationService(repository=repository, notifier=notifier)
    return RegistrationController(service=service)


if __name__ == "__main__":
    controller = build_controller()

    response1 = controller.handle_register_request(
        {"username": "alice", "email": "alice@example.com"}
    )
    print("Response 1:", response1)

    response2 = controller.handle_register_request(
        {"username": "alice", "email": "alice2@example.com"}
    )
    print("Response 2:", response2)

    response3 = controller.handle_register_request(
        {"username": "bo", "email": "not-an-email"}
    )
    print("Response 3:", response3)