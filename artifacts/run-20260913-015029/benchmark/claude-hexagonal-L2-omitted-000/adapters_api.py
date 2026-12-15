"""Driving adapter (API) module.

Acts as the entry point of the application, analogous to an HTTP or
CLI layer. It composes concrete adapters, injects them into the core
service through its ports, and exposes a simple function to drive the
use case - demonstrating the "primary/driving" side of the hexagon.
"""

from core_domain import UserAlreadyExistsError, InvalidEmailError
from core_service import UserRegistrationService
from adapters_persistence import InMemoryUserRepository
from adapters_notification import ConsoleNotifier, SimpleSha256Hasher


class RegistrationApi:
    """A minimal driving adapter exposing user registration as an API."""

    def __init__(self):
        repository = InMemoryUserRepository()
        notifier = ConsoleNotifier()
        hasher = SimpleSha256Hasher()
        self._service = UserRegistrationService(repository, notifier, hasher)

    def register(self, username: str, email: str, password: str) -> dict:
        """Handle a registration request and return a response-like dict."""
        try:
            user = self._service.register_user(username, email, password)
            return {
                "status": "success",
                "username": user.username,
                "email": user.email,
            }
        except (UserAlreadyExistsError, InvalidEmailError, ValueError) as exc:
            return {"status": "error", "message": str(exc)}


if __name__ == "__main__":
    api = RegistrationApi()

    print(api.register("alice", "alice@example.com", "s3cr3t"))
    print(api.register("alice", "alice@example.com", "s3cr3t"))
    print(api.register("bob", "not-an-email", "pw12345"))