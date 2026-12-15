"""Presentation layer: entry point exposing the use cases to the outside.

This module simulates a thin HTTP/API controller layer. It depends on
the application service and wires up a concrete infrastructure
implementation, but contains no business logic of its own.
"""

from domain_entity import DomainError
from application_service import UserRegistrationService
from infrastructure_repository import InMemoryUserRepository


class UserRegistrationController:
    """Controller translating external requests into application calls.

    Responsible only for request/response shaping and error translation
    into simple dict-based "HTTP-like" responses.
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register(self, request: dict) -> dict:
        """Handle a registration request payload and return a response dict."""
        try:
            email = request["email"]
            password = request["password"]
        except KeyError as exc:
            return {"status": 400, "error": f"Missing field: {exc}"}

        try:
            result = self._service.register(email, password)
        except DomainError as exc:
            return {"status": 422, "error": str(exc)}

        return {
            "status": 201,
            "data": {"user_id": result.user_id, "email": result.email},
        }

    def handle_deactivate(self, user_id: str) -> dict:
        """Handle a deactivation request for the given user id."""
        try:
            self._service.deactivate_user(user_id)
        except Exception as exc:  # covers DomainLookupError and DomainError
            return {"status": 404, "error": str(exc)}
        return {"status": 200, "data": {"user_id": user_id, "is_active": False}}


def build_app() -> UserRegistrationController:
    """Composition root wiring infrastructure into the application service."""
    repository = InMemoryUserRepository()
    service = UserRegistrationService(repository)
    return UserRegistrationController(service)


if __name__ == "__main__":
    controller = build_app()

    response = controller.handle_register(
        {"email": "alice@example.com", "password": "supersecret"}
    )
    print("Register response:", response)

    duplicate_response = controller.handle_register(
        {"email": "alice@example.com", "password": "anotherpass"}
    )
    print("Duplicate response:", duplicate_response)

    if response["status"] == 201:
        deactivate_response = controller.handle_deactivate(response["data"]["user_id"])
        print("Deactivate response:", deactivate_response)