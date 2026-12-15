"""Presentation layer: exposes the registration use case through a
simple, framework-agnostic request/response API (simulating an HTTP
controller without any third-party web framework).
"""

from application_service import (
    UserRegistrationService,
    RegisterUserRequest,
    UserAlreadyExistsError,
)
from domain_entity import InvalidEmailError, WeakPasswordError
from infrastructure_repository import InMemoryUserRepository


class RegistrationController:
    """Presentation-layer controller handling incoming registration
    'requests' (e.g. simulating HTTP JSON payloads) and translating
    them into calls against the application service.
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register(self, payload: dict) -> dict:
        """Handle a raw request payload and return a response payload.

        Mimics how a web framework view/handler would translate
        HTTP JSON into DTOs and back into JSON-like dicts.
        """
        try:
            request = RegisterUserRequest(
                email=payload.get("email", ""),
                password=payload.get("password", ""),
            )
            result = self._service.register(request)
            return {
                "status": 201,
                "body": {"user_id": result.user_id, "email": result.email},
            }
        except InvalidEmailError as exc:
            return {"status": 400, "body": {"error": str(exc)}}
        except WeakPasswordError as exc:
            return {"status": 400, "body": {"error": str(exc)}}
        except UserAlreadyExistsError as exc:
            return {"status": 409, "body": {"error": str(exc)}}


def build_default_controller() -> RegistrationController:
    """Composition root: wires infrastructure into the application
    service and returns a ready-to-use controller.
    """
    repository = InMemoryUserRepository()
    service = UserRegistrationService(user_repository=repository)
    return RegistrationController(service=service)


if __name__ == "__main__":
    controller = build_default_controller()

    print(controller.handle_register({"email": "alice@example.com", "password": "Secretpass1"}))
    print(controller.handle_register({"email": "alice@example.com", "password": "Secretpass1"}))
    print(controller.handle_register({"email": "not-an-email", "password": "Secretpass1"}))
    print(controller.handle_register({"email": "bob@example.com", "password": "short"}))