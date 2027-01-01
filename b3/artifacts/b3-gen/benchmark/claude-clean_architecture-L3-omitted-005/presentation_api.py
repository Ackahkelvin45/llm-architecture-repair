"""Presentation layer: a minimal HTTP-like controller and composition root.

Translates plain dict "requests" into application DTOs, invokes the
RegistrationService use case, and translates the result (or errors) back
into plain dict "responses". Also wires concrete infrastructure adapters
into the application service (composition root), since wiring code is
allowed to be simple factory functions.
"""

from domain_entities import DomainError, DuplicateUserError, InvalidEmailError
from application_service import RegistrationService, RegistrationRequest
from infrastructure_repository import InMemoryUserRepository
from infrastructure_hashing import Sha256PasswordHasher


class RegistrationController:
    """Presentation-layer controller exposing registration over a dict API.

    Acts as the boundary between the outside world (e.g. an HTTP
    framework) and the application service; contains no business logic
    itself, only request/response translation and error mapping.
    """

    def __init__(self, registration_service: RegistrationService):
        self._service = registration_service

    def handle_register(self, payload: dict) -> dict:
        """Handle a registration request payload and return a response dict."""
        try:
            request = RegistrationRequest(
                username=payload.get("username", ""),
                email=payload.get("email", ""),
                password=payload.get("password", ""),
            )
            result = self._service.register(request)
            return {
                "status": 201,
                "body": {
                    "user_id": result.user_id,
                    "username": result.username,
                    "email": result.email,
                },
            }
        except InvalidEmailError as exc:
            return {"status": 400, "body": {"error": str(exc)}}
        except DuplicateUserError as exc:
            return {"status": 409, "body": {"error": str(exc)}}
        except DomainError as exc:
            return {"status": 422, "body": {"error": str(exc)}}


def compose_registration_controller() -> RegistrationController:
    """Composition root: wire infrastructure adapters into the use case."""
    repository = InMemoryUserRepository()
    hasher = Sha256PasswordHasher()
    service = RegistrationService(user_repository=repository, password_hasher=hasher)
    return RegistrationController(registration_service=service)


if __name__ == "__main__":
    controller = compose_registration_controller()

    first_response = controller.handle_register(
        {"username": "alice", "email": "alice@example.com", "password": "s3cret"}
    )
    print("First registration:", first_response)

    duplicate_response = controller.handle_register(
        {"username": "alice2", "email": "alice@example.com", "password": "other"}
    )
    print("Duplicate registration:", duplicate_response)

    invalid_response = controller.handle_register(
        {"username": "bob", "email": "not-an-email", "password": "pw"}
    )
    print("Invalid email registration:", invalid_response)