"""Presentation layer: exposes the application's use cases to the outside
world via a simple simulated request/response API (standing in for an
HTTP framework such as Flask or FastAPI).
"""

from application_service import (
    UserRegistrationService,
    RegistrationRequest,
    ApplicationError,
)
from infrastructure_store import (
    InMemoryUserRepository,
    Sha256PasswordHasher,
    UuidIdGenerator,
)


class RegistrationController:
    """Handles incoming registration requests and formats responses.

    Translates plain dict-based "HTTP" payloads into application layer
    DTOs, invokes the use case, and converts results/errors back into
    simple response dictionaries. This isolates transport concerns from
    business logic.
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register(self, payload: dict) -> dict:
        """Process a registration payload and return a response dict."""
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
        except ApplicationError as exc:
            return {"status": 400, "body": {"error": str(exc)}}

    def handle_login(self, payload: dict) -> dict:
        """Process a login payload and return a response dict."""
        try:
            result = self._service.authenticate(
                payload.get("email", ""), payload.get("password", "")
            )
            return {
                "status": 200,
                "body": {
                    "user_id": result.user_id,
                    "username": result.username,
                    "email": result.email,
                },
            }
        except ApplicationError as exc:
            return {"status": 401, "body": {"error": str(exc)}}


def build_controller() -> RegistrationController:
    """Wire concrete infrastructure adapters into the application service."""
    repository = InMemoryUserRepository()
    hasher = Sha256PasswordHasher()
    id_generator = UuidIdGenerator()
    service = UserRegistrationService(repository, hasher, id_generator)
    return RegistrationController(service)


if __name__ == "__main__":
    controller = build_controller()

    register_response = controller.handle_register(
        {"username": "alice", "email": "alice@example.com", "password": "secret123"}
    )
    print("Register:", register_response)

    login_response = controller.handle_login(
        {"email": "alice@example.com", "password": "secret123"}
    )
    print("Login:", login_response)

    duplicate_response = controller.handle_register(
        {"username": "alice2", "email": "alice@example.com", "password": "secret123"}
    )
    print("Duplicate register:", duplicate_response)