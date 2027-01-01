"""Application layer: orchestrates the user registration use case."""

from domain_entity import User, UserAlreadyExistsError
from domain_interfaces import UserRepository, NotificationGateway


class RegistrationService:
    """Coordinates the registration of a new user as a single business operation.

    Depends only on domain ports (UserRepository, NotificationGateway); it
    never imports infrastructure directly, so persistence details remain
    swappable behind interfaces defined inward.

    properties: transactional
    """

    def __init__(self, repository: UserRepository, notifier: NotificationGateway):
        self._repository = repository
        self._notifier = notifier

    def register_user(self, email: str, name: str) -> User:
        """Register a new user, ensuring uniqueness and notifying them."""
        existing = self._repository.find_by_email(email)
        if existing is not None:
            raise UserAlreadyExistsError(email)

        user = User(email=email, name=name)
        self._repository.save(user)
        self._notifier.send_welcome_email(user)
        return user