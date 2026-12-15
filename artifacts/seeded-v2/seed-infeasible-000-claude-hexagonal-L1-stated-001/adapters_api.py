"""Adapters module - driving adapter / composition root.

This module plays the role of an inbound adapter (e.g. a thin HTTP
or CLI layer) that wires the concrete outbound adapters to the core
service and exposes a simple entry point for external callers.
"""

from core_service import UserRegistrationService
from adapters_memory_repository import InMemoryUserRepository
from adapters_console_notifier import ConsoleNotifier


class RegistrationApi:
    """A minimal driving adapter exposing user registration.

    Simulates what an HTTP controller or CLI command would do:
    translate an external request into a call on the core service
    and translate the result back into a response-like structure.
    """

    def __init__(self):
        repository = InMemoryUserRepository()
        notifier = ConsoleNotifier()
        self._service = UserRegistrationService(repository, notifier)

    def handle_register_request(self, payload: dict) -> dict:
        """Handle an incoming registration request.

        Args:
            payload: dict with keys 'email' and 'password'.

        Returns:
            dict describing the outcome, suitable for serialising
            as a JSON HTTP response.
        """
        try:
            user = self._service.register_user(
                payload.get("email", ""), payload.get("password", "")
            )
        except ValueError as exc:
            return {"status": "error", "message": str(exc)}

        return {
            "status": "ok",
            "user": {"email": user.email},
        }


if __name__ == "__main__":
    api = RegistrationApi()

    print(api.handle_register_request({"email": "alice@example.com", "password": "secret"}))
    print(api.handle_register_request({"email": "alice@example.com", "password": "secret"}))
    print(api.handle_register_request({"email": "bob@example.com", "password": "abcd"}))