"""Application core (use case layer) for the Hexagonal Architecture example.

Implements the business logic for user registration by orchestrating
calls to the outbound ports. This module depends only on ports and
domain objects, never on concrete adapters.
"""

from core_domain import User, UserAlreadyExistsError, InvalidUserDataError
from ports_repository import (
    UserRepositoryPort,
    NotificationPort,
    RegistrationInputPort,
)


class UserRegistrationService(RegistrationInputPort):
    """Core business service that handles user registration.

    This class implements the inbound port and depends only on the
    outbound ports (repository and notification), fulfilling the
    dependency-inversion principle central to hexagonal architecture.
    """

    def __init__(self, repository: UserRepositoryPort, notifier: NotificationPort):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, username: str, email: str) -> User:
        """Register a new user, ensuring uniqueness and validity.

        Raises:
            UserAlreadyExistsError: if a user with the same username exists.
            InvalidUserDataError: if the underlying data fails validation.
        """
        try:
            user = User(username=username, email=email)
        except ValueError as exc:
            raise InvalidUserDataError(str(exc)) from exc

        existing = self._repository.find_by_username(username)
        if existing is not None:
            raise UserAlreadyExistsError(username)

        self._repository.save(user)
        self._notifier.notify_registration(user)
        return user