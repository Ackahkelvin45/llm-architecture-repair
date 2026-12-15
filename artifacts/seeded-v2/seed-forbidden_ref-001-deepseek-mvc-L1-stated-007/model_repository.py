"""Persistence abstraction for the model layer.

Defines a repository interface and an in-memory implementation. This
module is part of the *model* layer and therefore must not import the
controller or the view.
"""

from model_entities import User


class UserRepository:
    """Abstract storage contract for users.

    The application service depends on this abstraction rather than on a
    concrete storage implementation.
    """

    def find_by_username(self, username):
        """Return a user with the given username or ``None``."""
        raise NotImplementedError

    def find_by_email(self, email):
        """Return a user with the given email or ``None``."""
        raise NotImplementedError

    def save(self, user):
        """Persist the given user and return it."""
        raise NotImplementedError


class InMemoryUserRepository(UserRepository):
    """A simple in-memory implementation of :class:`UserRepository`."""

    def __init__(self):
        self._by_username = {}
        self._by_email = {}

    def find_by_username(self, username):
        return self._by_username.get(username.strip().lower())

    def find_by_email(self, email):
        return self._by_email.get(email.strip().lower())

    def save(self, user):
        self._by_username[user.username] = user
        self._by_email[user.email] = user
        return user