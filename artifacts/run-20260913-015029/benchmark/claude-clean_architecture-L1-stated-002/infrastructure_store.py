"""Infrastructure layer: concrete persistence implementation and wiring."""

from domain_entity import User, UserRepository


class InMemoryUserRepository(UserRepository):
    """A simple in-memory implementation of the UserRepository interface."""

    def __init__(self):
        self._users = {}
        self._counter = 0

    def get_by_username(self, username: str):
        for user in self._users.values():
            if user.username == username:
                return user
        return None

    def add(self, user: User) -> None:
        self._users[user.user_id] = user

    def next_id(self) -> int:
        self._counter += 1
        return self._counter


if __name__ == "__main__":
    # Composition root: infrastructure wires application and presentation
    # together. Infrastructure has no restrictions on what it may import.
    from application_service import UserRegistrationService
    from presentation_api import RegistrationController

    repository = InMemoryUserRepository()
    service = UserRegistrationService(repository)
    controller = RegistrationController(service)

    print(controller.handle_registration_request(
        {"username": "alice", "email": "alice@example.com"}
    ))
    print(controller.handle_registration_request(
        {"username": "alice", "email": "alice2@example.com"}
    ))
    print(controller.handle_registration_request(
        {"username": "bob", "email": "not-an-email"}
    ))