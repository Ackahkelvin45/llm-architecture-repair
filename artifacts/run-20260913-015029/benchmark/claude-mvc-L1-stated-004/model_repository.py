"""Persistence layer for User entities.

This module MUST NOT import controller or view modules.
It only depends on model_entity, staying within the model layer.
"""

from model_entity import User


class UserRepository:
    """In-memory repository responsible for storing and retrieving User objects.

    In a real system this would talk to a database; here we simulate
    persistence with a dictionary keyed by username.
    """

    def __init__(self):
        self._storage = {}

    def exists(self, username: str) -> bool:
        """Return True if a user with the given username is already stored."""
        return username in self._storage

    def save(self, user: User) -> None:
        """Persist a User instance, keyed by its username."""
        if not isinstance(user, User):
            raise TypeError("save() expects a User instance")
        self._storage[user.username] = user

    def find_by_username(self, username: str):
        """Return the stored User or None if not found."""
        return self._storage.get(username)

    def all_users(self):
        """Return a list of all stored users."""
        return list(self._storage.values())