"""Presentation layer: a minimal in-process "API" controller plus the
composition root that wires all layers together.

In a real deployment this controller would sit behind an HTTP framework;
here it models the request/response cycle with plain dictionaries so the
example stays dependency-free.
"""

from domain_entity import DomainError
from application_service import (
    RegisterUserService,
    RegisterUserRequest,
    UserAlreadyExistsError,
)
from infrastructure_store import (
    InMemoryUserRepository,
    Sha256PasswordHasher,
    SequentialIdGenerator,
)


class RegistrationController:
    """Presentation-layer controller translating HTTP-like requests
    into application-layer use case calls, and results back into
    plain-dictionary responses with status codes.
    """

    def __init__(self, service: RegisterUserService):
        self._service = service

    def handle_register(self, payload: dict) -> dict:
        """Handle a registration request payload, returning a response dict
        with an HTTP-style 'status' field and a 'body'.
        """
        email = payload.get("email", "")
        password = payload.get("password", "")

        request = RegisterUserRequest(email=email, password=password)

        try:
            result = self._service.register(request)
        except UserAlreadyExistsError as exc:
            return {"status": 409, "body": {"error": str(exc)}}
        except DomainError as exc:
            return {"status": 400, "body": {"error": str(exc)}}

        return {
            "status": 201,
            "body": {"user_id": result.user_id, "email": result.email},
        }


def create_controller() -> RegistrationController:
    """Composition root: wire infrastructure adapters into the
    application service, then wrap it in a presentation controller.
    """
    user_repository = InMemoryUserRepository()
    password_hasher = Sha256PasswordHasher()
    id_generator = SequentialIdGenerator()

    service = RegisterUserService(
        user_repository=user_repository,
        password_hasher=password_hasher,
        id_generator=id_generator,
    )

    return RegistrationController(service)


def main():
    """Demonstrate the wired registration feature end to end."""
    controller = create_controller()

    responses = [
        controller.handle_register(
            {"email": "alice@example.com", "password": "supersecret"}
        ),
        controller.handle_register(
            {"email": "alice@example.com", "password": "anotherpass"}
        ),
        controller.handle_register({"email": "bad-email", "password": "1234"}),
    ]

    for response in responses:
        print(response)


if __name__ == "__main__":
    main()