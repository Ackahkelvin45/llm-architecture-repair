"""Domain entities for the user registration feature.

This module belongs to the *core* of the hexagon. It knows nothing about
frameworks, storage backends, or transport protocols.
"""


class User:
    """A registered user of the system.

    Encapsulates the identity and invariants of a user account.
    """

    def __init__(self, user_id: str, email: str, password_hash: str) -> None:
        if not email or "@" not in email:
            raise ValueError("email must be a valid address")
        if not password_hash:
            raise ValueError("password_hash must not be empty")
        self._user_id = user_id
        self._email = email
        self._password_hash = password_hash

    @property
    def user_id(self) -> str:
        """Return the unique identifier of the user."""
        return self._user_id

    @property
    def email(self) -> str:
        """Return the user's email address."""
        return self._email

    @property
    def password_hash(self) -> str:
        """Return the stored password hash."""
        return self._password_hash

    def change_email(self, new_email: str) -> None:
        """Replace the user's email after validating it."""
        if not new_email or "@" not in new_email:
            raise ValueError("email must be a valid address")
        self._email = new_email


class RegistrationError(Exception):
    """Raised when a user registration cannot be completed."""


# ports_repository.py
"""Ports (interfaces) required and provided by the core domain.

This module belongs to the *ports* layer. It must not import the core
entities nor any adapter implementation.
"""

from abc import ABC, abstractmethod


class UserRepositoryPort(ABC):
    """Driven port describing how users are persisted."""

    @abstractmethod
    def find_by_email(self, email: str) -> dict:
        """Return a stored user record or None if not present."""
        raise NotImplementedError

    @abstractmethod
    def save(self, record: dict) -> None:
        """Persist a user record."""
        raise NotImplementedError


class PasswordHasherPort(ABC):
    """Driven port describing password hashing behaviour."""

    @abstractmethod
    def hash(self, raw_password: str) -> str:
        """Return a deterministic hash for the given password."""
        raise NotImplementedError


class NotificationPort(ABC):
    """Driven port for notifying a user of successful registration."""

    @abstractmethod
    def send_welcome(self, email: str) -> None:
        """Send a welcome message to the given email address."""
        raise NotImplementedError


class RegistrationPresenterPort(ABC):
    """Driving port consumed by the outside world to register users."""

    @abstractmethod
    def register(self, email: str, password: str) -> dict:
        """Register a new user and return a result payload."""
        raise NotImplementedError


# core_service.py
"""Business logic for registering users.

This module belongs to the *core* of the hexagon. It depends only on the
abstract ports and on domain entities, never on concrete adapters.
"""

import uuid

from core_entity import RegistrationError, User
from ports_repository import (
    NotificationPort,
    PasswordHasherPort,
    RegistrationPresenterPort,
    UserRepositoryPort,
)


class RegistrationService(RegistrationPresenterPort):
    """Application service that implements the registration use case."""

    def __init__(
        self,
        repository: UserRepositoryPort,
        hasher: PasswordHasherPort,
        notifier: NotificationPort,
    ) -> None:
        self._repository = repository
        self._hasher = hasher
        self._notifier = notifier

    def register(self, email: str, password: str) -> dict:
        """Create a user, persist it, notify it, and return a summary."""
        if not password or len(password) < 8:
            raise RegistrationError("password must have at least 8 characters")
        if self._repository.find_by_email(email) is not None:
            raise RegistrationError(f"email already registered: {email}")

        user = User(
            user_id=str(uuid.uuid4()),
            email=email,
            password_hash=self._hasher.hash(password),
        )

        self._repository.save(
            {
                "user_id": user.user_id,
                "email": user.email,
                "password_hash": user.password_hash,
            }
        )
        self._notifier.send_welcome(user.email)

        return {"user_id": user.user_id, "email": user.email}


# adapters_store.py
"""Driving/driven adapters for persistence and notification.

This module belongs to the *adapters* layer. It implements the ports with
concrete, framework-free technology.
"""

from ports_repository import NotificationPort, UserRepositoryPort


class InMemoryUserRepository(UserRepositoryPort):
    """Adapter that stores users in a dict held in memory."""

    def __init__(self) -> None:
        self._records: dict[str, dict] = {}

    def find_by_email(self, email: str) -> dict:
        """Return the stored record matching the email, or None."""
        for record in self._records.values():
            if record["email"] == email:
                return record
        return None

    def save(self, record: dict) -> None:
        """Store a user record keyed by its user_id."""
        self._records[record["user_id"]] = record

    def all(self) -> list:
        """Return every stored record (useful for tests and wiring)."""
        return list(self._records.values())


class PlainPasswordHasher:
    """Adapter that hashes passwords with a plain, reversible scheme."""

    def hash(self, raw_password: str) -> str:
        """Return a simple hash for the supplied password."""
        return "hashed:" + raw_password[::-1]


class ConsoleNotification(NotificationPort):
    """Adapter that prints welcome messages to standard output."""

    def __init__(self) -> None:
        self.sent_to: list = []

    def send_welcome(self, email: str) -> None:
        """Record and print a welcome notification for the email."""
        self.sent_to.append(email)
        print(f"[notification] welcome to {email}")


# adapters_api.py
"""Driving adapter exposing registration over a callable interface.

This module belongs to the *adapters* layer. It translates external calls
into use-case invocations and maps domain errors to transport errors.
"""

from core_entity import RegistrationError


class RegistrationApiAdapter:
    """Thin adapter that exposes RegistrationService to callers."""

    def __init__(self, service) -> None:
        self._service = service

    def register_user(self, email: str, password: str) -> dict:
        """Handle an external registration request.

        Returns a transport-friendly payload with a status code.
        """
        try:
            result = self._service.register(email, password)
        except RegistrationError as error:
            return {"status": 400, "error": str(error)}
        return {"status": 201, "body": result}