"""Presentation layer: exposes the use case to external callers.

This module simulates a thin API/controller layer that translates
raw input (e.g. HTTP request payloads) into application DTOs, invokes
the application service, and formats the result for the caller. It
depends on the application layer but not on infrastructure details
directly (the repository is injected from outside, e.g. a composition
root).
"""

from application_service import (
    UserRegistrationService,
    RegisterUserRequest,
    ApplicationError,
)


class UserRegistrationController:
    """Handles incoming registration requests and formats responses.

    Acts as the boundary between the outside world (HTTP, CLI, etc.)
    and the application layer's use cases.
    """

    def __init__(self, registration_service: UserRegistrationService):
        self._service = registration_service

    def handle_register(self, payload: dict) -> dict:
        """Process a raw registration payload and return a response dict.

        Expected payload keys: 'username', 'email'.
        """
        username = payload.get("username", "")
        email = payload.get("email", "")

        request = RegisterUserRequest(username=username, email=email)

        try:
            result = self._service.register_user(request)
        except ApplicationError as exc:
            return {"status": "error", "message": str(exc)}

        return {
            "status": "success",
            "data": {
                "user_id": result.user_id,
                "username": result.username,
                "email": result.email,
            },
        }


def build_controller() -> UserRegistrationController:
    """Composition root helper: wires infrastructure into the controller."""
    from infrastructure_store import InMemoryUserRepository

    repository = InMemoryUserRepository()
    service = UserRegistrationService(repository)
    return UserRegistrationController(service)


if __name__ == "__main__":
    controller = build_controller()

    response1 = controller.handle_register(
        {"username": "alice", "email": "alice@example.com"}
    )
    print(response1)

    response2 = controller.handle_register(
        {"username": "alice2", "email": "alice@example.com"}
    )
    print(response2)