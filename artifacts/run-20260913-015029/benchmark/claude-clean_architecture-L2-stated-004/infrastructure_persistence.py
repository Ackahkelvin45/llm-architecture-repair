"""Infrastructure layer persistence adapter for the user registration feature."""

from domain_entity import User, UserRepository


class InMemoryUserRepository(UserRepository):
    """
    In-memory implementation of the UserRepository interface, standing in
    for a real database adapter.
    """

    def __init__(self):
        self._storage = {}

    def save(self, user: User) -> None:
        self._storage[user.email] = user

    def find_by_email(self, email: str):
        return self._storage.get(email)