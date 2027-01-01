"""Application layer: use-case orchestration and business logic services.

This module contains the RegistrationService, which coordinates domain
entities and ports to fulfil the "register a new user" use case. It
depends only on the domain layer and on application-level ports, never
on concrete infrastructure or presentation details.
"""

from domain_entity import User, Email, Password, DomainError
from application_ports import UserRepository, NotificationGateway


class RegistrationError(Exception):
    """Raised when a registration use case cannot be completed."""


class EmailAlreadyTakenError(RegistrationError):
    """Raised when attempting to register an email that already exists."""


class RegistrationResult:
    """Simple data holder describing the outcome of a registration attempt."""

    def __init__(self, user_id, email):
        self.user_id = user_id
        self.email = email

    def __repr__(self):
        return f"RegistrationResult(user_id={self.user_id}, email={self.email})"


class RegistrationService:
    """Business logic service that registers new users.

    This is the central use-case coordinator: it validates input via
    domain value objects, checks invariants through the repository
    port, persists the new user, and triggers a welcome notification.
    """

    def __init__(self, user_repository: UserRepository, notifier: NotificationGateway):
        self._user_repository = user_repository
        self._notifier = notifier

    def register(self, raw_email, raw_password):
        """Register a new user and return a RegistrationResult.

        Raises EmailAlreadyTakenError or RegistrationError (wrapping any
        domain validation failure) on failure.
        """
        try:
            email = Email(raw_email)
            password = Password(raw_password)
        except DomainError as exc:
            raise RegistrationError(str(exc)) from exc

        existing = self._user_repository.find_by_email(email.value)
        if existing is not None:
            raise EmailAlreadyTakenError(f"Email already registered: {email}")

        new_id = self._user_repository.next_identity()
        user = User(user_id=new_id, email=email, password=password)
        saved_user = self._user_repository.save(user)

        self._notifier.send_welcome_message(saved_user.email.value)

        return RegistrationResult(user_id=saved_user.user_id, email=saved_user.email.value)