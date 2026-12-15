"""Presentation layer: exposes application use cases via a simple
request/response style controller (simulating an HTTP API endpoint)."""

from application_service import UserRegistrationService, RegistrationError
from infrastructure_store import InMemoryUserRepository


class UserRegistrationController:
    """Presentation-layer controller that adapts incoming request-like
    dictionaries into calls on the application service, and formats
    the outcome as a response dictionary (mimicking an HTTP handler).
    """

    def __init__(self, registration_service: UserRegistrationService):
        self._registration_service = registration_service

    def handle_register_request(self, request: dict) -> dict:
        """Handle a registration request payload.

        Expects request to contain 'email' and 'password' keys.
        Returns a dict simulating an HTTP-style response with a
        'status_code' and either 'body' or 'error'.
        """
        email = request.get("email", "")
        password = request.get("password", "")

        try:
            result = self._registration_service.register(email=email, password=password)
        except RegistrationError as exc:
            return {"status_code": 400, "error": str(exc)}

        return {
            "status_code": 201,
            "body": {"user_id": result.user_id, "email": result.email},
        }


def build_default_controller() -> UserRegistrationController:
    """Composition helper wiring infrastructure, application, and
    presentation layers together for runtime use."""
    repository = InMemoryUserRepository()
    service = UserRegistrationService(repository)
    return UserRegistrationController(service)


if __name__ == "__main__":
    controller = build_default_controller()

    response1 = controller.handle_register_request(
        {"email": "alice@example.com", "password": "secret123"}
    )
    print(response1)

    response2 = controller.handle_register_request(
        {"email": "alice@example.com", "password": "anotherpass"}
    )
    print(response2)