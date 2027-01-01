"""Domain layer: core entities, value objects, exceptions and repository
interface for the user-registration feature.

This module must never import application, presentation or infrastructure
modules -- it is the innermost layer of Clean Architecture.
"""

import abc


class User:
    """Domain entity representing a registered user.

    Carries only data and invariants that are meaningful to the business,
    independent of how it is stored or exposed.
    """

    def __init__(self, user_id, username, email, password_hash):
        if not username or not username.strip():
            raise InvalidRegistrationDataError("username must not be empty")
        if "@" not in email:
            raise InvalidRegistrationDataError("email must contain '@'")
        self.user_id = user_id
        self.username = username
        self.email = email
        self.password_hash = password_hash

    def __repr__(self):
        return f"User(id={self.user_id!r}, username={self.username!r})"


class InvalidRegistrationDataError(Exception):
    """Raised when data supplied for registration violates domain rules."""


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a username that already exists."""


class UserRepository(abc.ABC):
    """Abstract repository port defining persistence operations for User.

    The domain depends only on this interface; concrete storage technology
    is supplied by the infrastructure layer via dependency inversion.
    """

    @abc.abstractmethod
    def get_by_username(self, username):
        """Return a User with the given username, or None if not found."""
        raise NotImplementedError

    @abc.abstractmethod
    def add(self, user):
        """Persist a new User instance."""
        raise NotImplementedError

    @abc.abstractmethod
    def next_identity(self):
        """Produce a new unique identifier for a User."""
        raise NotImplementedError