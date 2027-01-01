"""Application layer for user registration.

Orchestrates domain entities and repository ports to fulfil the
registration use case. Business rules live in the domain layer; this
service coordinates them and enforces transaction-like flow.
"""

from __future__ import annotations

from typing import Any, Dict

from domain_entity import User, Email


class RegistrationRepositoryPort:
    """Port describing persistence operations required by RegistrationService."""

    def save(self, user: User) -> None:
        raise NotImplementedError

    def find_by_email(self, email: str) -> User | None:
        raise NotImplementedError

    def find_by_id(self, user_id: str) -> User | None:
        raise NotImplementedError


class RegistrationService:
    """Business-logic service coordinating user registration."""

    def __init__(self, repository: RegistrationRepositoryPort) -> None:
        self._repository = repository

    def register(self, email: str, password: str, display_name: str) -> Dict[str, Any]:
        """Register a new user after validating inputs and uniqueness."""
        if not password or len(password) < 8:
            raise ValueError("password must be at least 8 characters")

        if not display_name.strip():
            raise ValueError("display_name must not be blank")

        normalized_email = Email(email).value

        existing = self._repository.find_by_email(normalized_email)
        if existing is not None:
            raise ValueError("email is already registered")

        user = User.register(
            email=normalized_email,
            password=password,
            display_name=display_name,
        )
        self._repository.save(user)

        return {"user_id": user.user_id, "email": user.email}

    def get_user(self, user_id: str) -> User:
        """Return the user with the given id or raise LookupError."""
        user = self._repository.find_by_id(user_id)
        if user is None:
            raise LookupError(f"user {user_id!r} not found")
        return user