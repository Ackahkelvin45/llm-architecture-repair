import hashlib
from abc import ABC, abstractmethod
from typing import Optional

from domain_entity import User, Email, DomainValidationError


class DuplicateUserError(Exception):
    """Raised when attempting to register a username or email that already exists."""


class UserRepositoryInterface(ABC):
    """Port defining the persistence contract required by the application layer.

    Infrastructure adapters must implement this interface; the application
    layer never depends on concrete storage details.
    """

    @abstractmethod
    def save(self, user: User) -> None:
        raise NotImplementedError

    @abstractmethod
    def get_by_username(self, username: str) -> Optional[User]:
        raise NotImplementedError

    @abstractmethod
    def get_by_email(self, email: Email) -> Optional[User]:
        raise NotImplementedError


class PasswordHasher:
    """Simple stateless helper that hashes plaintext passwords.

    Uses only the standard library so the whole program stays dependency-free.
    """

    @staticmethod
    def hash(plain_password: str) -> str:
        if not plain_password or len(plain_password) < 6:
            raise DomainValidationError("Password must be at least 6 characters long")
        return hashlib.sha256(plain_password.encode("utf-8")).hexdigest()


class UserRegistrationService:
    """Application service coordinating the user-registration use case.

    Contains the business workflow: validate input, ensure uniqueness,
    build the domain entity, persist it and return the result. This class
    depends only on abstractions (UserRepositoryInterface), never on
    concrete infrastructure implementations.
    """

    def __init__(self, repository: UserRepositoryInterface):
        self._repository = repository

    def register_user(self, username: str, email_address: str, plain_password: str) -> User:
        email = Email(email_address)  # raises DomainValidationError if invalid

        if self._repository.get_by_username(username) is not None:
            raise DuplicateUserError(f"Username '{username}' is already taken")
        if self._repository.get_by_email(email) is not None:
            raise DuplicateUserError(f"Email '{email.address}' is already registered")

        password_hash = PasswordHasher.hash(plain_password)
        user = User.new(username=username, email=email, password_hash=password_hash)

        self._repository.save(user)
        return user