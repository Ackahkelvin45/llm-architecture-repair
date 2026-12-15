"""Adapters module: driving (primary) adapter exposing the application
as a simple simulated HTTP-like API.

This adapter translates external requests into calls against the core
UserRegistrationService, keeping the core ignorant of transport details.
"""

from core_service import UserRegistrationService
from core_domain import DuplicateUserError
from adapters_memory_repository import InMemoryUserRepository
from adapters_notification import ConsoleNotificationAdapter


class UserRegistrationApi:
    """Simulated REST-style API adapter for user registration.

    Exposes plain Python methods that mimic HTTP endpoints, delegating
    all business logic to the injected UserRegistrationService.
    """

    def __init__(self, service: UserRegistrationService):
        self._service = service

    def post_register(self, username: str, email: str) -> dict:
        """Simulate POST /users - register a new user."""
        try:
            user = self._service.register_user(username, email)
            return {"status": 201, "body": {"id": user.user_id, "username": user.username}}
        except DuplicateUserError as exc:
            return {"status": 409, "body": {"error": str(exc)}}
        except ValueError as exc:
            return {"status": 400, "body": {"error": str(exc)}}

    def get_users(self) -> dict:
        """Simulate GET /users - list all registered users."""
        users = self._service.list_users()
        return {
            "status": 200,
            "body": [{"id": u.user_id, "username": u.username, "email": u.email} for u in users],
        }


def build_default_api() -> UserRegistrationApi:
    """Wire up concrete adapters into the core service (composition root)."""
    repository = InMemoryUserRepository()
    notifier = ConsoleNotificationAdapter()
    service = UserRegistrationService(repository, notifier)
    return UserRegistrationApi(service)


if __name__ == "__main__":
    api = build_default_api()
    print(api.post_register("alice", "alice@example.com"))
    print(api.post_register("alice", "alice2@example.com"))  # duplicate
    print(api.get_users())