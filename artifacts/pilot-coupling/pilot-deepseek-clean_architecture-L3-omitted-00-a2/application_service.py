"""Application layer: orchestrates domain logic and infrastructure concerns."""

from typing import Optional

from domain_entity import User
from domain_validation import UsernameValidator, EmailValidator, PasswordValidator
from domain_repository import UserRepository
from infrastructure_password import PasswordHasher
from infrastructure_clock import Clock


class RegistrationError(Exception):
    """Raised when a user registration cannot be completed."""


class UserRegistrationService:
    """Holds the business logic for registering a new user."""

    def __init__(
        self,
        repository: UserRepository,
        hasher: PasswordHasher,
        clock: Clock,
        username_validator: Optional[UsernameValidator] = None,
        email_validator: Optional[EmailValidator] = None,
        password_validator: Optional[PasswordValidator] = None,
    ) -> None:
        self._repository = repository
        self._hasher = hasher
        self._clock = clock
        self._username_validator = username_validator or UsernameValidator()
        self._email_validator = email_validator or EmailValidator()
        self._password_validator = password_validator or PasswordValidator()

    def register_user(self, username: str, email: str, password: str) -> User:
        """Register a new user after validating and persisting the data."""
        if not self._username_validator.is_valid(username):
            raise RegistrationError("invalid username")
        if not self._email_validator.is_valid(email):
            raise RegistrationError("invalid email")
        if not self._password_validator.is_valid(password):
            raise RegistrationError("invalid password")

        if self._repository.find_by_username(username) is not None:
            raise RegistrationError("username already taken")
        if self._repository.find_by_email(email) is not None:
            raise RegistrationError("email already registered")

        user = User(
            user_id=self._repository.next_id(),
            username=username,
            email=email,
            password_hash=self._hasher.hash(password),
            created_at=self._clock.now(),
        )
        self._repository.save(user)
        return user