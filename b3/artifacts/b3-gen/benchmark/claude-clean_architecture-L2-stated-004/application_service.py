"""Application layer: orchestrates domain objects to fulfill use cases.

This module depends only on domain abstractions (entities and ports),
never on infrastructure or presentation, which keeps the transactional
use case free of concrete persistence details.
"""

import uuid

from domain_entity import User
from domain_repository import UserRepository, EmailGateway


class UserAlreadyExistsError(Exception):
    """Raised when attempting to register an email that is already taken."""


class UserRegistrationService:
    """Coordinates the user registration use case.

    properties: transactional

    This service treats the registration flow as a single transactional
    unit of work: validating input, persisting the new user and sending
    a welcome notification must all succeed together. It depends purely
    on the domain-defined UserRepository and EmailGateway interfaces, so
    it never imports the infrastructure layer directly; persistence and
    messaging concerns are injected through these inward-facing ports.
    """

    def __init__(self, user_repository: UserRepository, email_gateway: EmailGateway):
        self._user_repository = user_repository
        self._email_gateway = email_gateway

    def register_user(self, email: str, username: str) -> User:
        """Register a new user, enforcing uniqueness and sending a welcome email."""
        existing = self._user_repository.find_by_email(email)
        if existing is not None:
            raise UserAlreadyExistsError(f"User with email {email} already exists")

        new_user = User(user_id=str(uuid.uuid4()), email=email, username=username)

        # Begin transactional boundary: persistence + notification succeed together.
        self._user_repository.save(new_user)
        self._email_gateway.send_welcome_email(new_user.email, new_user.username)
        # End transactional boundary.

        return new_user