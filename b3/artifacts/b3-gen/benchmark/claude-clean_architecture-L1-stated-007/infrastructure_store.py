"""Infrastructure layer: concrete persistence adapter implementing the
domain's UserRepository port using an in-memory dictionary.

Infrastructure is allowed to depend on the domain layer (to implement its
interfaces); it has no restriction against depending on other layers.
"""

from domain_entity import UserRepository, User


class InMemoryUserRepository(UserRepository):
    """In-memory implementation of UserRepository, useful for demos/tests.

    Stores users keyed by username in a plain dict and generates simple
    incrementing integer identities.
    """

    def __init__(self):
        self._users_by_username = {}
        self._next_id = 1

    def get_by_username(self, username):
        """Return the stored User for username, or None if absent."""
        return self._users_by_username.get(username)

    def add(self, user: User):
        """Store the given user, keyed by its username."""
        self._users_by_username[user.username] = user

    def next_identity(self):
        """Return and advance a simple incrementing integer id."""
        new_id = self._next_id
        self._next_id += 1
        return new_id