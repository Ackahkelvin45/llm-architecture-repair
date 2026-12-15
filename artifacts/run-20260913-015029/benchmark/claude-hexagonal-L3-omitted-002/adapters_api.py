"""Driving (primary) adapter exposing the registration feature as a
simple API-like interface, simulating an HTTP/CLI entry point.

This adapter translates external requests into calls on the core
application service, without containing any business logic itself.
"""

from core_service import UserRegistrationService, DuplicateUserError
from adapters_repository import InMemoryUserRepository
from adapters_notification import ConsoleNotificationAdapter


class RegistrationApiAdapter:
    """Primary adapter that exposes user registration to external clients.

    Simulates a REST endpoint handler: accepts raw request-like data,
    invokes the core service, and returns a response dictionary.
    """

    def __init__(self, service: UserRegistrationService = None):
        if service is None:
            repository = InMemoryUserRepository()
            notifier = ConsoleNotificationAdapter()
            service = UserRegistrationService(repository, notifier)
        self._service = service

    def handle_register_request(self, request: dict) -> dict:
        """Handle an incoming registration request payload."""
        try:
            username = request.get("username")
            email = request.get("email")
            user = self._service.register_user(username, email)
            return {
                "status": 201,
                "body": {
                    "user_id": user.user_id,
                    "username": user.username,
                    "email": user.email,
                },
            }
        except DuplicateUserError as exc:
            return {"status": 409, "body": {"error": str(exc)}}
        except ValueError as exc:
            return {"status": 400, "body": {"error": str(exc)}}

    def handle_get_user_request(self, user_id: str) -> dict:
        """Handle an incoming request to fetch a user by id."""
        try:
            user = self._service.get_user(user_id)
            return {
                "status": 200,
                "body": {
                    "user_id": user.user_id,
                    "username": user.username,
                    "email": user.email,
                },
            }
        except ValueError as exc:
            return {"status": 404, "body": {"error": str(exc)}}


if __name__ == "__main__":
    api = RegistrationApiAdapter()
    result = api.handle_register_request(
        {"username": "alice", "email": "alice@example.com"}
    )
    print(result)

    duplicate_result = api.handle_register_request(
        {"username": "alice2", "email": "alice@example.com"}
    )
    print(duplicate_result)

    fetched = api.handle_get_user_request(result["body"]["user_id"])
    print(fetched)