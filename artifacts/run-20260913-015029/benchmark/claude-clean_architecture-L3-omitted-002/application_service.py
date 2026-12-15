"""Application layer: orchestrates use cases using domain entities and ports.

This module depends only on the domain layer. It contains the business
logic for the "user registration" use case, coordinating validation,
uniqueness checks and persistence via the repository interface.
"""

import uuid
from dataclasses import dataclass

from domain_entity import User, EmailAddress, UserRepository, DomainError


class ApplicationError(Exception):
    """Raised when a use case cannot be completed due to application-level
    rules (e.g. duplicate registration)."""


@dataclass
class RegisterUserRequest:
    """Data Transfer Object carrying input data for user registration."""

    username: str
    email: str


@dataclass
class RegisterUserResponse:
    """Data Transfer Object carrying the result of a successful
    registration."""

    user_id: str
    username: str
    email: str


class RegistrationService:
    """Application service holding the business logic for registering a
    new user.

    It depends on the abstract UserRepository port, never on a concrete
    infrastructure implementation, keeping it independent of frameworks
    and databases.
    """

    def __init__(self, user_repository: UserRepository):
        self._user_repository = user_repository

    def register_user(self, request: RegisterUserRequest) -> RegisterUserResponse:
        """Execute the user registration use case.

        Validates uniqueness of username/email, builds the domain entity,
        persists it and returns a response DTO.
        """
        if not request.username or not request.username.strip():
            raise ApplicationError("Username must not be empty.")

        if self._user_repository.get_by_username(request.username) is not None:
            raise ApplicationError(f"Username '{request.username}' is already taken.")

        try:
            email = EmailAddress(request.email)
        except DomainError as exc:
            raise ApplicationError(str(exc)) from exc

        if self._user_repository.get_by_email(str(email)) is not None:
            raise ApplicationError(f"Email '{email}' is already registered.")

        user = User(
            user_id=str(uuid.uuid4()),
            username=request.username.strip(),
            email=email,
        )
        self._user_repository.save(user)

        return RegisterUserResponse(
            user_id=user.user_id,
            username=user.username,
            email=str(user.email),
        )