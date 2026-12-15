"""Adapters module: driving API adapter.

Acts as the primary (driving) adapter that exposes the application core
to the outside world. In a real deployment this could be a REST
controller; here it is modelled as a small in-process controller class
that wires concrete adapters into the core service and exposes simple
methods representing HTTP-style operations.
"""

from typing import Dict, Any, List

from core_service import UserRegistrationService
from core_domain import DomainError
from adapters_persistence import InMemoryUserRepository
from adapters_notification import ConsoleNotificationAdapter


class RegistrationController:
    """Driving adapter exposing user registration as simple API calls.

    Wires concrete infrastructure adapters (repository, notifier) into
    the core UserRegistrationService, and translates domain results and
    errors into plain dictionaries suitable for an API response.
    """

    def __init__(self) -> None:
        repository = InMemoryUserRepository()
        notifier = ConsoleNotificationAdapter()
        self._service = UserRegistrationService(repository=repository, notifier=notifier)

    def post_register(self, email: str, name: str) -> Dict[str, Any]:
        """Handle a registration request and return a response dict."""
        try:
            user = self._service.register_user(email=email, name=name)
        except DomainError as exc:
            return {"status": "error", "message": str(exc)}
        return {
            "status": "ok",
            "user": {"email": user.email, "name": user.name},
        }

    def get_users(self) -> List[Dict[str, str]]:
        """Return all registered users as a list of dictionaries."""
        return [
            {"email": u.email, "name": u.name}
            for u in self._service.list_registered_users()
        ]


def main() -> None:
    """Demonstrate the wired hexagonal application end to end."""
    controller = RegistrationController()

    print(controller.post_register("alice@example.com", "Alice"))
    print(controller.post_register("bob@example.com", "Bob"))
    print(controller.post_register("alice@example.com", "Alice Again"))  # duplicate
    print(controller.post_register("not-an-email", "Broken"))  # invalid

    print("Registered users:", controller.get_users())


if __name__ == "__main__":
    main()