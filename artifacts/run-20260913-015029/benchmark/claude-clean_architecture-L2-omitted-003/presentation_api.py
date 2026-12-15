"""Presentation layer: exposes the use cases through a simple API surface.

This module wires together infrastructure and application layers and
translates raw request-like dictionaries into calls against the
application service, then formats results back into plain dictionaries
(as a stand-in for HTTP JSON responses).
"""

from application_service import UserRegistrationService
from infrastructure_store import InMemoryUserRepository


class UserRegistrationController:
    """Presentation-layer controller handling registration-related requests.

    Acts as the entry point that a web framework (Flask/FastAPI/etc.)
    would route HTTP requests through, keeping framework concerns
    separate from business logic.
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register_request(self, request: dict) -> dict:
        """Handle a registration request payload and return a response dict."""
        email = request.get("email", "")
        password = request.get("password", "")
        display_name = request.get("display_name", "")

        result = self._service.register(email, password, display_name)
        status_code = 201 if result.success else 400
        return {"status_code": status_code, "body": result.to_dict()}

    def handle_rename_request(self, request: dict) -> dict:
        """Handle a rename request payload and return a response dict."""
        email = request.get("email", "")
        new_display_name = request.get("display_name", "")

        result = self._service.rename_user(email, new_display_name)
        status_code = 200 if result.success else 400
        return {"status_code": status_code, "body": result.to_dict()}


def build_default_controller() -> UserRegistrationController:
    """Composition root: assembles concrete infrastructure and services."""
    repository = InMemoryUserRepository()
    service = UserRegistrationService(repository)
    return UserRegistrationController(service)


if __name__ == "__main__":
    controller = build_default_controller()

    register_request = {
        "email": "alice@example.com",
        "password": "s3cretpass",
        "display_name": "Alice",
    }
    response = controller.handle_register_request(register_request)
    print("Register response:", response)

    duplicate_response = controller.handle_register_request(register_request)
    print("Duplicate register response:", duplicate_response)

    rename_request = {
        "email": "alice@example.com",
        "display_name": "Alice Wonderland",
    }
    rename_response = controller.handle_rename_request(rename_request)
    print("Rename response:", rename_response)

    invalid_request = {
        "email": "not-an-email",
        "password": "short",
        "display_name": "Bob",
    }
    invalid_response = controller.handle_register_request(invalid_request)
    print("Invalid register response:", invalid_response)