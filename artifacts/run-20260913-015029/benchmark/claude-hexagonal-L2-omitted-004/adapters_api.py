"""Adapter layer: simple driving (primary) adapter exposing the use case.

Simulates an HTTP/CLI entry point that translates external requests into
calls on the application core service. In a real system this could be a
Flask/FastAPI controller; here it is a plain callable class to keep the
example dependency-free.
"""

from core_service import UserRegistrationService
from core_domain import DomainError
from ports_repository import UserRepositoryPort
from ports_notifier import NotifierPort


class RegistrationApiAdapter:
    """Driving adapter that exposes user registration as a request handler.

    Translates a plain dict "request" into a call to the core
    UserRegistrationService, and formats the response as a dict, mimicking
    an HTTP JSON API layer.
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def handle_register_request(self, request: dict) -> dict:
        """Handle an incoming registration request payload."""
        try:
            user = self._service.register_user(
                username=request["username"],
                email=request["email"],
                plain_password=request["password"],
            )
            return {
                "status": "success",
                "user_id": user.user_id,
                "username": user.username,
                "email": user.email,
            }
        except DomainError as exc:
            return {"status": "error", "message": str(exc)}
        except KeyError as exc:
            return {"status": "error", "message": f"Missing field: {exc}"}


if __name__ == "__main__":
    # Simple wiring/demo of the hexagonal architecture in action.
    from adapters_persistence import InMemoryUserRepository
    from adapters_notification import ConsoleNotifierAdapter

    repository: UserRepositoryPort = InMemoryUserRepository()
    notifier: NotifierPort = ConsoleNotifierAdapter()

    registration_service = UserRegistrationService(repository, notifier)
    api = RegistrationApiAdapter(registration_service)

    response1 = api.handle_register_request(
        {"username": "alice", "email": "alice@example.com", "password": "secret123"}
    )
    print(response1)

    response2 = api.handle_register_request(
        {"username": "alice2", "email": "alice@example.com", "password": "other"}
    )
    print(response2)

    print("All users:", registration_service.list_users())