"""Application layer: orchestrates use cases using domain + ports."""

from __future__ import annotations

from typing import List

from domain_entity import DomainError, User, UserRepository
from domain_rules import Rules


class RegistrationService:
    """Use-case orchestrator for registering and querying users.

    It depends only on the domain entities/rules and the repository port,
    never on concrete infrastructure.
    """

    def __init__(self, repository: UserRepository) -> None:
        self._repository = repository

    def register(self, email: str, name: str, password: str) -> User:
        """Register a new user after validating all business rules."""
        clean_email = Rules.normalize_email(email)
        Rules.validate_email(clean_email)
        Rules.validate_password(password)

        if not name or not name.strip():
            raise DomainError("Name must not be empty")

        if self._repository.find_by_email(clean_email) is not None:
            raise DomainError(f"Email already registered: {clean_email}")

        new_user = User(user_id=0, email=clean_email, name=name.strip())
        return self._repository.add(new_user)

    def deactivate(self, email: str) -> User:
        """Deactivate an existing user by email."""
        clean_email = Rules.normalize_email(email)
        user = self._repository.find_by_email(clean_email)
        if user is None:
            raise DomainError(f"No user found for email: {clean_email}")
        user.deactivate()
        return user

    def list_users(self) -> List[User]:
        """Return all registered users."""
        return self._repository.list_all()