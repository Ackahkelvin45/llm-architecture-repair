"""Adapters module - driving/presentation side.

Simulates an inbound HTTP API adapter that drives the core application
through the UserRegistrationService. Wires together concrete adapters
(driven side) with the core service, forming the complete hexagon.
"""

from core_service import UserRegistrationService
from core_domain import DomainError
from adapters_repository import InMemoryUserRepository, ConsoleNotificationAdapter


class RegistrationApiController:
    """Simulated REST controller exposing a user-registration endpoint.

    In a real system this would be backed by a web framework (e.g. Flask
    or FastAPI), but since only the standard library is allowed, this
    class emulates request/response handling with plain dictionaries.
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register_request(self, request: dict) -> dict:
        """Handles an inbound 'HTTP-like' registration request."""
        try:
            user = self._service.register_user(
                username=request.get("username"),
                email=request.get("email"),
                password=request.get("password"),
            )
            return {
                "status": 201,
                "body": {"id": user.id, "username": user.username, "email": user.email},
            }
        except DomainError as exc:
            return {"status": 400, "body": {"error": str(exc)}}

    def handle_login_request(self, request: dict) -> dict:
        """Handles an inbound 'HTTP-like' login request."""
        ok = self._service.authenticate(
            username=request.get("username"),
            password=request.get("password"),
        )
        if ok:
            return {"status": 200, "body": {"message": "authenticated"}}
        return {"status": 401, "body": {"error": "invalid credentials"}}


def build_application() -> RegistrationApiController:
    """Composition root: wires adapters into the core service."""
    repository = InMemoryUserRepository()
    notifier = ConsoleNotificationAdapter()
    service = UserRegistrationService(repository=repository, notifier=notifier)
    return RegistrationApiController(service=service)


if __name__ == "__main__":
    controller = build_application()

    response1 = controller.handle_register_request(
        {"username": "alice", "email": "alice@example.com", "password": "s3cret"}
    )
    print(response1)

    response2 = controller.handle_register_request(
        {"username": "alice", "email": "other@example.com", "password": "xyz"}
    )
    print(response2)

    response3 = controller.handle_login_request(
        {"username": "alice", "password": "s3cret"}
    )
    print(response3)