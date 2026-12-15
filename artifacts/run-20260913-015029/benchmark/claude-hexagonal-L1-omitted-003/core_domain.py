"""Core domain module for the Hexagonal Architecture user registration feature.

This module contains the domain entities and the application core service
(the "hexagon") that implements the inbound port and depends only on the
outbound ports (abstractions), never on concrete adapters.
"""

from ports_input import RegistrationInputPort
from ports_output import UserRepositoryPort, NotificationPort


class User:
    """Domain entity representing a registered user."""

    def __init__(self, username: str, email: str):
        self.username = username
        self.email = email

    def __repr__(self):
        return f"User(username={self.username!r}, email={self.email!r})"


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register a username that already exists."""
    pass


class InvalidRegistrationDataError(Exception):
    """Raised when registration input data fails domain validation."""
    pass


class UserRegistrationService(RegistrationInputPort):
    """Business logic service implementing the registration use case.

    This class is the heart of the hexagon: it fulfills the inbound port
    contract and depends solely on outbound port abstractions, allowing
    any adapter implementation to be plugged in without changing this code.
    """

    def __init__(self, user_repository: UserRepositoryPort, notifier: NotificationPort):
        self._user_repository = user_repository
        self._notifier = notifier

    def register_user(self, username: str, email: str) -> User:
        if not username or not email or "@" not in email:
            raise InvalidRegistrationDataError("Username and a valid email are required.")

        existing = self._user_repository.find_by_username(username)
        if existing is not None:
            raise UserAlreadyExistsError(f"User '{username}' already exists.")

        user = User(username=username, email=email)
        self._user_repository.save(user)
        self._notifier.notify(f"Welcome {user.username}! Registration successful.")
        return user