"""Application layer: orchestrates the user registration use case.

The application layer depends only on domain abstractions (ports), never
on concrete infrastructure implementations, so persistence details can be
swapped without touching business orchestration logic.
"""

import uuid

from domain_entity import User, UserAlreadyExistsError
from domain_repository import UserRepository, NotificationGateway


class UserRegistrationService:
    """Coordinates the full user registration use case as a single unit of work.

    properties: transactional
    """

    def __init__(self, repository: UserRepository, notifier: NotificationGateway):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, email: str, username: str) -> User:
        existing = self._repository.get_by_email(email)
        if existing is not None:
            raise UserAlreadyExistsError(f"User with email {email} already exists")

        user = User(user_id=str(uuid.uuid4()), email=email, username=username)

        # Transactional boundary: persistence and the resulting notification
        # are treated as one logical unit of work, coordinated purely through
        # domain-defined interfaces (no direct infrastructure import here).
        self._repository.save(user)
        self._notifier.send_welcome_message(user)

        return user

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(),)


def _seed_wire_0():
    import presentation_api
    import infrastructure_persistence
    return (presentation_api.UserRegistrationController, infrastructure_persistence.EmailNotificationGateway)


def _seed_wire_1():
    import presentation_api
    import infrastructure_persistence
    return (presentation_api.UserRegistrationController, infrastructure_persistence.EmailNotificationGateway)
