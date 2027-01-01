"""Driving adapter exposing the registration use case over a simulated API,
plus the composition root that wires core, ports and adapters together."""
from core_service import RegistrationService
from adapters_infrastructure import InMemoryUserRepository, ConsoleNotificationAdapter


class RegistrationController:
    """Driving adapter that simulates an HTTP endpoint for user registration."""

    def __init__(self, service: RegistrationService):
        self._service = service

    def handle_register_request(self, payload: dict) -> dict:
        """Handles an incoming registration request payload and returns a response dict."""
        try:
            user = self._service.register_user(payload["name"], payload["email"])
            return {
                "status": 201,
                "body": {"user_id": user.user_id, "name": user.name, "email": user.email},
            }
        except Exception as error:
            return {"status": 400, "body": {"error": str(error)}}


def create_app() -> RegistrationController:
    """Composition root: instantiates adapters, injects them into the core
    service, and returns a ready-to-use driving adapter (controller)."""
    repository = InMemoryUserRepository()
    notifier = ConsoleNotificationAdapter()
    service = RegistrationService(repository, notifier)
    return RegistrationController(service)


if __name__ == "__main__":
    app = create_app()
    print(app.handle_register_request({"name": "Alice", "email": "alice@example.com"}))
    print(app.handle_register_request({"name": "Alice Again", "email": "alice@example.com"}))
    print(app.handle_register_request({"name": "Bob", "email": "not-an-email"}))