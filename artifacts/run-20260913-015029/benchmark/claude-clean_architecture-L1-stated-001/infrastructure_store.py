"""Infrastructure layer: concrete repository implementation and wiring.

Implements the domain's UserRepository interface using an in-memory
store, and acts as the composition root that assembles the
application service and presentation layer for a runnable demo.
"""

from typing import Dict, Optional

from domain_entity import User, UserRepository
from application_service import UserRegistrationService
from presentation_api import RegistrationController


class InMemoryUserRepository(UserRepository):
    """A simple in-memory implementation of the UserRepository contract.

    Suitable for tests and demos; stores users in a plain dictionary
    keyed by email.
    """

    def __init__(self):
        self._users: Dict[str, User] = {}

    def add_user(self, user: User) -> None:
        self._users[user.email] = user

    def get_user_by_email(self, email: str) -> Optional[User]:
        return self._users.get(email)


def build_registration_controller() -> RegistrationController:
    """Composition root: wire infrastructure, application, and presentation."""
    repository = InMemoryUserRepository()
    service = UserRegistrationService(repository)
    controller = RegistrationController(service)
    return controller


if __name__ == "__main__":
    controller = build_registration_controller()

    response = controller.handle_registration_request(
        {"name": "Ada Lovelace", "email": "ada@example.com", "password": "secret123"}
    )
    print(response)

    duplicate_response = controller.handle_registration_request(
        {"name": "Ada Clone", "email": "ada@example.com", "password": "another1"}
    )
    print(duplicate_response)