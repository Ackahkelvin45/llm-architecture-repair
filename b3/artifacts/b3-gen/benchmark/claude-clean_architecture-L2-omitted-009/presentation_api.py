"""Presentation layer: exposes the registration use case to callers.

This module simulates a thin HTTP-like controller that translates raw
request data into calls against the application service and formats
the results/errors as response-like dictionaries. It also contains the
composition root that wires together infrastructure and application
objects.
"""

from application_service import (
    RegistrationService,
    RegistrationError,
    EmailAlreadyTakenError,
)
from infrastructure_store import InMemoryUserRepository, ConsoleNotificationGateway


class RegistrationController:
    """Presentation-layer controller handling registration requests."""

    def __init__(self, registration_service: RegistrationService):
        self._registration_service = registration_service

    def handle_register_request(self, request_body):
        """Process a registration request dict and return a response dict.

        Expected request_body keys: 'email', 'password'.
        """
        email = request_body.get("email")
        password = request_body.get("password")

        try:
            result = self._registration_service.register(email, password)
        except EmailAlreadyTakenError as exc:
            return {"status": 409, "error": str(exc)}
        except RegistrationError as exc:
            return {"status": 400, "error": str(exc)}

        return {
            "status": 201,
            "data": {"user_id": result.user_id, "email": result.email},
        }


def build_registration_controller():
    """Composition root: wire infrastructure and application objects together."""
    repository = InMemoryUserRepository()
    notifier = ConsoleNotificationGateway()
    service = RegistrationService(user_repository=repository, notifier=notifier)
    return RegistrationController(service)


def main():
    """Demonstrate the registration feature end to end."""
    controller = build_registration_controller()

    first_response = controller.handle_register_request(
        {"email": "alice@example.com", "password": "alice1234"}
    )
    print("First registration response:", first_response)

    duplicate_response = controller.handle_register_request(
        {"email": "alice@example.com", "password": "anotherpass1"}
    )
    print("Duplicate registration response:", duplicate_response)

    invalid_response = controller.handle_register_request(
        {"email": "not-an-email", "password": "short"}
    )
    print("Invalid registration response:", invalid_response)


if __name__ == "__main__":
    main()