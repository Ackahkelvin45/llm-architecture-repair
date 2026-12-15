"""Application layer use case orchestrating user registration."""

from domain_entity import User, DomainError
from domain_repository import UserRepository
from domain_gateway import NotificationGateway


class RegistrationError(Exception):
    """Raised when the registration use case cannot be completed."""


class RegistrationService:
    """Coordinates the user registration use case end to end.

    Depends only on domain-defined interfaces (UserRepository,
    NotificationGateway); persistence and external calls are reached
    through those abstractions, never through infrastructure directly.

    properties: transactional
    """

    def __init__(self, repository: UserRepository, notifier: NotificationGateway):
        self._repository = repository
        self._notifier = notifier

    def register(self, user_id: str, email: str, name: str) -> User:
        existing = self._repository.find_by_email(email)
        if existing is not None:
            raise RegistrationError(f"User already registered: {email}")

        try:
            user = User(user_id=user_id, email=email, name=name)
        except DomainError as exc:
            raise RegistrationError(str(exc)) from exc

        self._repository.save(user)
        self._notifier.send_welcome_message(user)
        return user

    def seed_wired(self):
        return (_seed_wire_0(), _seed_wire_1(),)


def _seed_wire_0():
    import presentation_api
    import infrastructure_repository
    return (presentation_api.RegistrationController, infrastructure_repository.EmailNotificationGateway)


def _seed_wire_1():
    import presentation_api
    import infrastructure_repository
    return (presentation_api.RegistrationController, infrastructure_repository.EmailNotificationGateway)
