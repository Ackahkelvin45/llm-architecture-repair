"""Adapters layer: driving adapter exposing the application core through a
simple synchronous API/controller interface, simulating an HTTP endpoint."""

from core_service import UserRegistrationService, UserAlreadyExistsError
from core_domain import InvalidUserDataError
from adapters_repository import InMemoryUserRepository
from adapters_notification import ConsoleNotificationAdapter


class RegistrationController:
    """Driving adapter that wires ports/adapters and handles requests
    on behalf of an external transport (e.g. HTTP, CLI, RPC)."""

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register_request(self, payload: dict) -> dict:
        """Simulate handling an incoming registration request."""
        username = payload.get("username", "")
        email = payload.get("email", "")
        try:
            user = self._service.register_user(username, email)
            return {
                "status": 201,
                "body": {"username": user.username, "email": user.email},
            }
        except UserAlreadyExistsError as exc:
            return {"status": 409, "body": {"error": str(exc)}}
        except InvalidUserDataError as exc:
            return {"status": 400, "body": {"error": str(exc)}}


def build_default_controller() -> RegistrationController:
    """Factory wiring concrete adapters into the core service (composition root)."""
    repository = InMemoryUserRepository()
    notifier = ConsoleNotificationAdapter()
    service = UserRegistrationService(repository=repository, notifier=notifier)
    return RegistrationController(service=service)


if __name__ == "__main__":
    controller = build_default_controller()

    responses = [
        controller.handle_register_request({"username": "alice", "email": "alice@example.com"}),
        controller.handle_register_request({"username": "alice", "email": "alice2@example.com"}),
        controller.handle_register_request({"username": "bo", "email": "bo@example.com"}),
        controller.handle_register_request({"username": "carol", "email": "not-an-email"}),
    ]

    for response in responses:
        print(response)