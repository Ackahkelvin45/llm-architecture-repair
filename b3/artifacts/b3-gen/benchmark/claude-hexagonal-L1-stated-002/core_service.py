"""Application/business logic layer.

Holds the RegistrationService, which coordinates domain entities and
ports to implement the user-registration use case. This module may
depend on core_domain and on ports (abstractions), but never on
concrete adapters, per the architectural constraints.
"""

from core_domain import User, UserAlreadyExistsError
from ports_repository import UserRepositoryPort
from ports_notifier import NotificationPort


class RegistrationService:
    """Coordinates user registration business rules.

    Depends only on port abstractions (dependency inversion), so any
    concrete adapter satisfying those ports can be plugged in at
    composition time.
    """

    def __init__(self, repository: UserRepositoryPort, notifier: NotificationPort):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, username: str, email: str) -> User:
        """Register a new user, enforcing uniqueness, and notify them.

        Raises UserAlreadyExistsError if the username is taken.
        """
        existing = self._repository.get_by_username(username)
        if existing is not None:
            raise UserAlreadyExistsError(username)

        new_id = self._repository.next_id()
        user = User(user_id=new_id, username=username, email=email)

        self._repository.save(user)
        self._notifier.send_welcome_message(email=user.email, username=user.username)

        return user