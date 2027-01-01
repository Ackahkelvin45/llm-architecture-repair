"""Adapter module: primary/driving adapter and composition root.

This module wires the core service together with concrete secondary
adapters, and exposes a simple controller simulating an inbound HTTP/API
entry point for the registration use case.
"""

from core_service import (
    UserRegistrationService,
    UserAlreadyExistsError,
    InvalidRegistrationError,
)
from adapters_persistence import InMemoryUserRepository
from adapters_notification import ConsoleNotificationAdapter


class RegistrationController:
    """Primary adapter that exposes the registration use case to callers.

    Translates simple request dictionaries into calls against the core
    service, and maps domain/service exceptions into response dictionaries,
    mimicking how a real HTTP controller might behave.
    """

    def __init__(self, service: UserRegistrationService) -> None:
        self._service = service

    def handle_register_request(self, request: dict) -> dict:
        """Process an inbound registration request and return a response dict."""
        username = request.get("username", "")
        email = request.get("email", "")

        try:
            user = self._service.register_user(username, email)
        except UserAlreadyExistsError as exc:
            return {"status": 409, "error": str(exc)}
        except InvalidRegistrationError as exc:
            return {"status": 400, "error": str(exc)}

        return {
            "status": 201,
            "data": {
                "id": user.user_id,
                "username": user.username,
                "email": user.email,
            },
        }


def build_controller() -> RegistrationController:
    """Factory function acting as the composition root for the feature."""
    repository = InMemoryUserRepository()
    notifier = ConsoleNotificationAdapter()
    service = UserRegistrationService(repository=repository, notifier=notifier)
    return RegistrationController(service=service)


if __name__ == "__main__":
    controller = build_controller()

    first_response = controller.handle_register_request(
        {"username": "alice", "email": "alice@example.com"}
    )
    print(first_response)

    duplicate_response = controller.handle_register_request(
        {"username": "alice", "email": "alice2@example.com"}
    )
    print(duplicate_response)

    invalid_response = controller.handle_register_request(
        {"username": "", "email": "not-an-email"}
    )
    print(invalid_response)