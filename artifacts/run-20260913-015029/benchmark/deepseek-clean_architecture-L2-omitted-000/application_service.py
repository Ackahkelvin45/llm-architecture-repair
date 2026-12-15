"""Application services: use cases orchestrating the domain layer."""

import uuid
from typing import Optional

from domain_entity import DomainError, Email, User
from domain_repository import UserRepository


class UserRegistrationService:
    """Coordinates the user registration use case."""

    def __init__(self, user_repository: UserRepository) -> None:
        self._users = user_repository

    def register(self, email: str, display_name: str) -> User:
        """Register a new user and return the created aggregate."""
        email_vo = Email(email)

        if self._users.find_by_email(email_vo) is not None:
            raise DomainError(f"Email already registered: {email_vo.value}")

        user = User(
            user_id=str(uuid.uuid4()),
            email=email_vo,
            display_name=display_name,
        )
        return self._users.save(user)

    def get_by_email(self, email: str) -> Optional[User]:
        """Look up a user by email via the repository port."""
        return self._users.find_by_email(Email(email))