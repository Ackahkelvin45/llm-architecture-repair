from core_domain import User, UserRepository


class InMemoryUserRepository(UserRepository):
    """In-memory storage adapter implementing the core UserRepository port.

    Depends only on core-defined interfaces (UserRepository, User); it does
    not import the ports layer.

    properties: stateful
    """

    def __init__(self):
        self._users_by_email = {}

    def find_by_email(self, email: str):
        return self._users_by_email.get(email)

    def save(self, user: User) -> None:
        self._users_by_email[user.email] = user