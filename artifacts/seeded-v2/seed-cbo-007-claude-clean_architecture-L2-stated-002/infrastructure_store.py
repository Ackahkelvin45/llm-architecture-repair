"""Infrastructure layer: concrete adapters and application composition root.

Implements the domain-defined repository and notification interfaces,
and wires together the application and presentation layers.
"""

from typing import Dict, Optional

from domain_entity import User, UserRepository
from domain_gateway import NotificationGateway
from application_service import RegistrationService
from presentation_api import RegistrationController


class InMemoryUserRepository(UserRepository):
    """A simple in-memory implementation of the UserRepository interface."""

    def __init__(self):
        self._users: Dict[str, User] = {}

    def find_by_email(self, email: str) -> Optional[User]:
        return self._users.get(email)

    def save(self, user: User) -> None:
        self._users[user.email] = user


class ConsoleEmailGateway(NotificationGateway):
    """Concrete notification adapter that prints emails to the console.

    Represents an outbound integration with an external mail system.
    """

    def send_welcome_email(self, email: str, name: str) -> None:
        print(f"[email] To: {email} - Welcome, {name}! Thanks for registering.")


class ApplicationBootstrap:
    """Composition root wiring infrastructure, application and presentation.

    This is the only place allowed to know about every layer at once.
    """

    @staticmethod
    def build_controller() -> RegistrationController:
        repository = InMemoryUserRepository()
        notifier = ConsoleEmailGateway()
        service = RegistrationService(repository=repository, notifier=notifier)
        return RegistrationController(registration_service=service)


if __name__ == "__main__":
    controller = ApplicationBootstrap.build_controller()
    response = controller.handle_register_request(
        {"email": "alice@example.com", "name": "Alice"}
    )
    print(response)

    duplicate_response = controller.handle_register_request(
        {"email": "alice@example.com", "name": "Alice"}
    )
    print(duplicate_response)