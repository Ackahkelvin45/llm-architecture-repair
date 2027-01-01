"""Presentation layer: a minimal request/response controller (API entry point).

Translates incoming raw request dictionaries into application-layer DTOs,
invokes the UserRegistrationService, and converts results or domain
errors into plain dictionaries suitable for serialization (e.g. JSON).

Also acts as the composition root: wiring functions construct and wire
together infrastructure and application objects, since no dedicated
wiring module is used in this layout.
"""

from application_service import RegistrationRequest, UserRegistrationService
from domain_entity import DomainError
from infrastructure_store import InMemoryUserRepository


class RegistrationController:
    """Presentation-layer controller exposing the registration use case.

    Acts as the boundary between the outside world (HTTP, CLI, etc.) and
    the application service, handling translation and error formatting.
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register(self, payload: dict) -> dict:
        """Handle a raw registration request and return a response dict."""
        try:
            request = RegistrationRequest(
                username=payload.get("username", ""),
                email=payload.get("email", ""),
                password=payload.get("password", ""),
            )
            result = self._service.register_user(request)
            return {
                "status": "success",
                "data": {
                    "user_id": result.user_id,
                    "username": result.username,
                    "email": result.email,
                },
            }
        except DomainError as exc:
            return {"status": "error", "message": str(exc)}


def create_controller() -> RegistrationController:
    """Factory function wiring infrastructure and application objects together."""
    repository = InMemoryUserRepository()
    service = UserRegistrationService(repository=repository)
    return RegistrationController(service=service)


def run_demo():
    """Run a small demonstration of the registration feature end-to-end."""
    controller = create_controller()

    responses = [
        controller.handle_register(
            {"username": "alice", "email": "alice@example.com", "password": "supersecret"}
        ),
        controller.handle_register(
            {"username": "alice2", "email": "alice@example.com", "password": "supersecret"}
        ),
        controller.handle_register(
            {"username": "bob", "email": "not-an-email", "password": "supersecret"}
        ),
        controller.handle_register(
            {"username": "carol", "email": "carol@example.com", "password": "123"}
        ),
    ]

    for response in responses:
        print(response)


if __name__ == "__main__":
    run_demo()