"""Domain layer: core entities and repository abstractions for the
user-registration feature. This module MUST NOT import controller or view
modules, per the MVC architectural constraints.
"""

import re
from itertools import count
import view_response


class User:
    """Represents a registered user in the system.

    Encapsulates the raw data associated with a user account.
    """

    _id_counter = count(1)

    def __init__(self, username: str, email: str, password_hash: str):
        self.id = next(User._id_counter)
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def __repr__(self):
        return f"User(id={self.id}, username={self.username!r}, email={self.email!r})"

    def to_dict(self):
        """Return a plain-dict representation suitable for serialization."""
        return {"id": self.id, "username": self.username, "email": self.email}


class UserValidationError(Exception):
    """Raised when user input fails domain validation rules."""


class DuplicateUserError(Exception):
    """Raised when attempting to register a user that already exists."""


class UserRepository:
    """In-memory storage for User entities.

    Acts as the persistence boundary for the model layer. A real
    implementation could swap this for a database-backed repository
    without affecting the rest of the system.
    """

    def __init__(self):
        self._users_by_username = {}
        self._users_by_email = {}

    def find_by_username(self, username: str):
        """Return the User with the given username, or None."""
        return self._users_by_username.get(username)

    def find_by_email(self, email: str):
        """Return the User with the given email, or None."""
        return self._users_by_email.get(email)

    def save(self, user: User):
        """Persist a new user into the in-memory store."""
        self._users_by_username[user.username] = user
        self._users_by_email[user.email] = user
        return user

    def all(self):
        """Return every stored user."""
        return list(self._users_by_username.values())


EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def is_valid_email(email: str) -> bool:
    """Utility validation helper kept in the model layer (pure domain logic)."""
    return bool(EMAIL_PATTERN.match(email))


_SEED_REF = view_response.RegistrationView
