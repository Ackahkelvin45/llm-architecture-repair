"""Model layer: domain entities, repository, and business logic service."""

import itertools
from dataclasses import dataclass


class UserValidationError(Exception):
    """Raised when user data fails business validation rules."""
    pass


@dataclass
class User:
    """Represents a registered user entity."""
    user_id: int
    username: str
    email: str


class UserRepository:
    """In-memory persistence store for User entities."""

    def __init__(self):
        self._users = {}
        self._id_counter = itertools.count(1)

    def add(self, username, email):
        user_id = next(self._id_counter)
        user = User(user_id=user_id, username=username, email=email)
        self._users[user_id] = user
        return user

    def get(self, user_id):
        return self._users.get(user_id)

    def find_by_username(self, username):
        for user in self._users.values():
            if user.username == username:
                return user
        return None

    def list_all(self):
        return list(self._users.values())


class UserService:
    """Holds the business logic for registering and retrieving users."""

    def __init__(self, repository: UserRepository):
        self._repository = repository

    def register_user(self, username, email):
        if not username or not isinstance(username, str):
            raise UserValidationError("Username must be a non-empty string")
        if not email or "@" not in email:
            raise UserValidationError("Invalid email address")
        if self._repository.find_by_username(username):
            raise UserValidationError(f"Username '{username}' is already taken")
        return self._repository.add(username, email)

    def get_user(self, user_id):
        if user_id is None:
            raise UserValidationError("user_id is required")
        user = self._repository.get(user_id)
        if user is None:
            raise UserValidationError(f"User with id {user_id} not found")
        return user

    def list_users(self):
        return self._repository.list_all()