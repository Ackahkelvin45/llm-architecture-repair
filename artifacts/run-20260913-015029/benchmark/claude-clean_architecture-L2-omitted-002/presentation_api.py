"""Presentation layer: exposes the use case to external callers.

This module simulates an HTTP-style API surface using plain Python
functions/classes. It translates raw request data into calls on the
application service and formats results/errors into response dicts,
without containing any business logic itself.
"""

from application_service import (
    UserRegistrationService,
    UserAlreadyExistsError,
)
from domain_entity import DomainError
from infrastructure_store import InMemoryUserRepository


class RegistrationController:
    """Presentation-layer controller that adapts external requests
    (e.g. simulated HTTP JSON payloads) to the UserRegistrationService
    use case, and adapts its results/errors back into response dicts.
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register_request(self, request_body: dict) -> dict:
        """Handle a "register user" request.

        Expects request_body like {"email": ..., "password": ...}.
        Returns a dict resembling an HTTP response with a status code
        and a JSON-serialisable body.
        """
        email = request_body.get("email", "")
        password = request_body.get("password", "")

        try:
            result = self._service.register(email, password)
        except DomainError as exc:
            return {"status": 400, "body": {"error": str(exc)}}
        except UserAlreadyExistsError as exc:
            return {"status": 409, "body": {"error": str(exc)}}

        return {
            "status": 201,
            "body": {"user_id": result.user_id, "email": result.email},
        }


def build_default_controller() -> RegistrationController:
    """Composition root: wires infrastructure, application, and
    presentation layers together for this feature.
    """
    repository = InMemoryUserRepository()
    service = UserRegistrationService(repository)
    return RegistrationController(service)


if __name__ == "__main__":
    controller = build_default_controller()

    response = controller.handle_register_request(
        {"email": "alice@example.com", "password": "Str0ngPass"}
    )
    print(response)

    duplicate_response = controller.handle_register_request(
        {"email": "alice@example.com", "password": "Str0ngPass"}
    )
    print(duplicate_response)

    invalid_response = controller.handle_register_request(
        {"email": "not-an-email", "password": "short"}
    )
    print(invalid_response)