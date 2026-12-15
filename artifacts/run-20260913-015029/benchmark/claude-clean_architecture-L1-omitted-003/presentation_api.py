"""Presentation layer: exposes the use case over a simple request/response
interface (simulating an HTTP API without any web framework dependency).

Depends on the application service to perform the actual work, and
translates domain/application exceptions into presentation-friendly
error responses.
"""
from typing import Any, Dict

from application_service import (
    UserRegistrationService,
    UserAlreadyExistsError,
)
from domain_entity import InvalidEmailError, WeakPasswordError
from infrastructure_store import InMemoryUserStore


class RegistrationController:
    """Presentation-layer controller for the user registration endpoint.

    Translates raw request dictionaries into calls on the application
    service, and formats the results (or errors) into response
    dictionaries suitable for serialization (e.g. to JSON).
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Handle an incoming registration request.

        Expected request shape: {"email": str, "password": str}
        Returns a response dict with a "status" key and either "data"
        or "error" depending on the outcome.
        """
        email = request.get("email", "")
        password = request.get("password", "")

        try:
            result = self._service.register(email, password)
        except InvalidEmailError as exc:
            return {"status": 400, "error": str(exc)}
        except WeakPasswordError as exc:
            return {"status": 400, "error": str(exc)}
        except UserAlreadyExistsError as exc:
            return {"status": 409, "error": str(exc)}

        return {
            "status": 201,
            "data": {"user_id": result.user_id, "email": result.email},
        }


def build_app() -> RegistrationController:
    """Composition root: wires infrastructure, application and presentation."""
    repository = InMemoryUserStore()
    service = UserRegistrationService(repository)
    return RegistrationController(service)


if __name__ == "__main__":
    controller = build_app()

    response1 = controller.handle_register_request(
        {"email": "alice@example.com", "password": "s3cretpw"}
    )
    print("First registration:", response1)

    response2 = controller.handle_register_request(
        {"email": "alice@example.com", "password": "s3cretpw"}
    )
    print("Duplicate registration:", response2)

    response3 = controller.handle_register_request(
        {"email": "not-an-email", "password": "s3cretpw"}
    )
    print("Invalid email:", response3)

    response4 = controller.handle_register_request(
        {"email": "bob@example.com", "password": "weak"}
    )
    print("Weak password:", response4)