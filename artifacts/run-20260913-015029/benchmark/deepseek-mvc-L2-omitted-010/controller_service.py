"""Application service orchestrating user registration business logic."""

import uuid

from model_entity import User, UserValidator
from model_hasher import PasswordHasher
from model_repository import UserRepository


class RegistrationService:
    """Coordinates validation, uniqueness checks and user persistence."""

    def __init__(
        self,
        repository: UserRepository,
        validator: UserValidator,
        hasher: PasswordHasher,
    ) -> None:
        self._repository = repository
        self._validator = validator
        self._hasher = hasher

    def register(self, username: str, email: str, password: str) -> User:
        """Validate input, enforce uniqueness and persist a new user."""
        self._validator.validate_username(username)
        self._validator.validate_email(email)
        self._validator.validate_password(password)

        if self._repository.get_by_username(username) is not None:
            raise ValueError("Username is already taken.")
        if self._repository.get_by_email(email) is not None:
            raise ValueError("Email is already registered.")

        user = User(
            user_id=str(uuid.uuid4()),
            username=username,
            email=email,
            password_hash=self._hasher.hash(password),
        )
        self._repository.add(user)
        return user